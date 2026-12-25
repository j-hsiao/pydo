import fcntl
import logging
import os
import re

from . import input as ip, uinput, input_event_codes as iec, structs

lg = logging.getLogger(__name__)

def _evs():
    """Group constants by event type."""
    evs = {
        ev.split('_', 1)[1]: []
        for ev in dir(iec)
        if ev.startswith('EV_') and ev not in ('EV_MAX', 'EV_CNT')
    }
    evs['BTN'] = evs['KEY']

    for ev, lst in evs.items():
        pre = ev + '_'
        ignore = [pre+_ for _ in ('MAX', 'CNT')]
        for k in dir(iec):
            if k.startswith(pre) and k not in ignore:
                lst.append(k)
    evs.pop('BTN')
    return evs
_evs = _evs()

class Device(object):
    """Generate events."""
    def __init__(self, *evs, **kwargs):
        """Initialize Device.

        evs: list of event types this device can create.
        kwargs: ev: codes
            codes: a regex pattern or a list of codes.
                If codes do not have the ev prefix, it will be added.
        """
        self.f = None
        name = kwargs.pop('name', 'pydo device')
        if isinstance(name, str):
            name = name.encode('utf-8')
        if not kwargs and not evs:
            evs = ('key', 'rel', 'abs')
        self.evs = {}
        for ev in evs:
            self.evs[ev.upper()] = _evs[ev.upper()]
        for ev, codes in kwargs.items():
            ev = ev.upper()
            pre = ev + '_'
            ecodes = []
            if isinstance(codes, str):
                pat = re.compile(codes)
                for code in _evs[ev]:
                    if pat.match(code):
                        ecodes.append(code)
            else:
                for code in codes:
                    if not code.startswith(pre):
                        code = pre+code
                    code = code.upper()
                    if getattr(iec, code, None) is None:
                        raise ValueError('Bad {} code: {}'.format(ev, code))
                    ecodes.append(code)
            self.evs[ev] = ecodes
        fd = os.open('/dev/uinput', os.O_WRONLY)
        self.f = os.fdopen(fd, 'wb')
        for ev in self.evs:
            if 'FF' in ev:
                raise ValueError('Force feedback not implemented.')
        self.codes = {}
        for ev, codes in self.evs.items():
            lg.debug('event: %s', ev)

            evtype = getattr(iec, 'EV_'+ev)
            if fcntl.ioctl(fd, uinput.UI_SET_EVBIT, evtype):
                raise OSError('ioctl failed {}'.format(ev))
            op = getattr(uinput, 'UI_SET_{}BIT'.format(ev))
            evcodes = set()
            for code in codes:
                lg.debug('  code: %s', code)
                evcode = getattr(iec, code)
                if fcntl.ioctl(fd, op, evcode):
                    raise OSError('ioctl failed {}'.format(code))
                evcodes.add(evcode)
            self.codes[evtype] = evcodes
        setup = structs.uinput_setup(
            structs.input_id(ip.BUS_USB, 0, 0, 0),
            name,
            0
        )
        if iec.EV_ABS in self.codes:
            xinfo = structs.input_absinfo(0, 0, 0xFFFF, 0, 0, 100)
            yinfo = structs.input_absinfo(0, 0, 0xFFFF, 0, 0, 100)

            xaxis = structs.uinput_abs_setup(iec.ABS_X, xinfo)
            yaxis = structs.uinput_abs_setup(iec.ABS_Y, yinfo)

            fcntl.ioctl(fd, uinput.UI_ABS_SETUP, xaxis.encode())
            fcntl.ioctl(fd, uinput.UI_ABS_SETUP, yaxis.encode())

        fcntl.ioctl(fd, uinput.UI_DEV_SETUP, setup.encode())
        fcntl.ioctl(fd, uinput.UI_DEV_CREATE)

    def __enter__(self):
        return self
    def __exit__(self, tp, exc, tb):
        self.close()

    def __del__(self):
        self.close()

    def generate(self, tp, code, val):
        self.f.write(structs.input_event(0, 0, tp, code, val).encode())
        self.flush()

    def write(self, data):
        self.f.write(data)
        self.flush()

    def close(self):
        if self.f is not None:
            try:
                fcntl.ioctl(self.f.fileno(), uinput.UI_DEV_DESTROY)
            except Exception:
                lg.error('UI_DEV_DESTROY failed.')
            try:
                self.f.close()
            except Exception:
                lg.error('Close failed.')
            finally:
                self.f = None


if __name__ == '__main__':
    import sys
    import asyncio
    import argparse
    import pwd
    import grp

    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    p = argparse.ArgumentParser()
    p.add_argument('-l', '--loglevel', default='info', help='[name=]value', nargs='*')
    p.add_argument('-p', '--path', help='unix socket path', default='/run/pydo/socket', type=os.path.abspath)
    p.add_argument('-o', '--owner', help='user[:group] to chown as owner.')
    p.add_argument('-P', '--permissions', help='permissions', type=(lambda i: int(i, 8)))
    p.add_argument('-e', '--events', nargs='*')

    args = p.parse_args()
    for lvl in args.loglevel:
        if '=' in lvl:
            name, lvl = lvl.split('=', 1)
        else:
            name = 'jhsiao.pydo'
        if lvl.isdigit():
            lvl = int(lvl)
        else:
            lvl = getattr(logging, lvl.upper(), logging.INFO)
        logging.getLogger(name).setLevel(lvl)

    class Handler(object):
        def __init__(self, dev):
            self.dev = dev

        async def handle(self, reader, writer):
            try:
                lg.info('new connection')
                ie = structs.input_event
                SYNREPORT = ie(0, 0, iec.EV_SYN, iec.SYN_REPORT, 0)
                while 1:
                    raw = await reader(ie.size)
                    assert len(raw) == ie.size
                    ev = ie.decode(raw)
                    if (SYNREPORT != ev) and (ev.code not in self.dev.codes.get(ev.type, ())):
                        lg.error('Drop conection: bad input_event %s', ev)
                        return
                    if ev.type == iec.EV_KEY and (ev.value < 0 or 1 < ev.value):
                        ev = ev(value=int(bool(ev.value)))
                        raw = ev.encode()
                    elif ev.type == iec.EV_ABS and ():
                        # TODO rescale value to proper range
                        pass
                    self.dev.write(raw)
            finally:
                writer.close()
                await writer.wait_closed()

    def handle_chown(path, owner):
        if not owner:
            return
        owner = args.owner.split(':')
        if len(owner) == 1:
            owner.append(owner[0])
        uid, gid = owner[:2]
        if uid.isdigit():
            uid = int(uid)
        else:
            uid = pwd.getpwnam(uid).pw_uid
        if gid.isdigit():
            gid = int(gid)
        else:
            gid = grp.getgrnam(gid).gr_gid
        os.chown(args.path, uid, gid)

    def handle_chmod(path, perms):
        if perms is not None:
            os.chmod(path, perms)

    async def run(args):
        with Device(
                'key', 'abs', 'rel',
                name='pydo device {}'.format(os.getpid())) as dev:
            handler = Handler(dev)
            if not os.path.isdir(os.path.dirname(args.path)):
                os.makedirs(os.path.dirname(args.path))
            async with await asyncio.start_unix_server(
                    handler.handle, args.path) as server:
                handle_chown(args.path, args.owner)
                handle_chmod(args.path, args.permissions)
                await server.serve_forever()
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        lg.info('server shutdown')
    finally:
        if os.path.exists(args.path):
            os.remove(args.path)
