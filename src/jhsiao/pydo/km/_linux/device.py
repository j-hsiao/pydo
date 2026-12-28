import fcntl
import logging
import os
import re

from . import input as ip, input_event_codes as iec, uinput, structs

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
            name: name for the device
            absrange: (x, y) max range for abs setup.
        """
        self.f = None
        name = kwargs.pop('name', 'pydo device')
        self.absrange = kwargs.pop('absrange', (0xffff, 0xffff))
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
            xinfo = structs.input_absinfo(0, 0, self.absrange[0], 0, 0, 100)
            yinfo = structs.input_absinfo(0, 0, self.absrange[1], 0, 0, 100)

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
        return self

    def write(self, data):
        self.f.write(data)
        return self

    def flush(self, data=structs.input_event(0, 0, iec.EV_SYN, iec.SYN_REPORT, 0).encode()):
        """Flush and syn_report"""
        self.f.write(data)
        self.f.flush()
        return self

    def close(self):
        if self.f is not None:
            try:
                fcntl.ioctl(self.f.fileno(), uinput.UI_DEV_DESTROY)
            except Exception:
                lg.exception('UI_DEV_DESTROY failed.')
            try:
                self.f.close()
            except Exception:
                lg.exception('Close failed.')
            finally:
                self.f = None

if __name__ == '__main__':
    import shlex
    import time
    import os
    with Device('key', 'rel', 'abs', name='pydo device {}'.format(os.getpid())) as dev:
        print(dev.evs)
        print(dev.codes)
        while 1:
            cmd = input('>>> ')
            if cmd == 'exit':
                break
            elif not cmd:
                continue
            cmd = shlex.split(cmd)
            try:
                if cmd[0] == 'click':
                    dev.generate(iec.EV_KEY, iec.BTN_LEFT, 1).flush()
                    time.sleep(0.05)
                    dev.generate(iec.EV_KEY, iec.BTN_LEFT, 0).flush()
                elif cmd[0] == 'move':
                    x, y = map(int, cmd[1:])
                    dev.generate(
                        iec.EV_ABS, iec.ABS_X, x).generate(
                        iec.EV_ABS, iec.ABS_Y, y).flush()
                elif cmd[0] == 'type':
                    for kname in cmd[1:]:
                        keycode = getattr(iec, 'KEY_'+kname)
                        dev.generate(iec.EV_KEY, keycode, 1).flush()
                        time.sleep(0.05)
                        dev.generate(iec.EV_KEY, keycode, 0).flush()
                        time.sleep(0.2)
                else:
                    lg.error('Unknown command %s', cmd[0])
            except Exception:
                lg.exception('Error.')
