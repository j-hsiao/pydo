import argparse
import asyncio
import grp
import logging
import os
import pwd
import subprocess as sp
import sys

from . import input as ip, uinput, input_event_codes as iec, structs, device


lg = logging.getLogger(__name__)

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
                lg.debug('Got event: %s', ev)
                if ev == SYNREPORT:
                    self.dev.flush()
                    continue
                if ev.code not in self.dev.codes.get(ev.type, ()):
                    lg.error('Drop conection: bad input_event %s', ev)
                    return
                if ev.type == iec.EV_KEY and (ev.value < 0 or 1 < ev.value):
                    ev = ev(value=int(bool(ev.value)))
                    raw = ev.encode()
                elif ev.type == iec.EV_ABS:
                    if  ev.code == iec.ABS_X:
                        if ev.value < 0:
                            ev.value = 0
                        elif ev.value > self.dev.absrange[0]:
                            ev.value = self.dev.absrange[0]
                    elif ev.code == iec.ABS_Y:
                        if ev.value < 0:
                            ev.value = 0
                        elif ev.value > self.dev.absrange[1]:
                            ev.value = self.dev.absrange[1]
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

def handle_loglevels(levels):
    for lvl in levels:
        if '=' in lvl:
            name, lvl = lvl.split('=', 1)
        else:
            name = 'jhsiao.pydo'
        if lvl.isdigit():
            lvl = int(lvl)
        else:
            lvl = getattr(logging, lvl.upper(), logging.INFO)
        logging.getLogger(name).setLevel(lvl)

async def run(args):
    with device.Device(
            'key', 'abs', 'rel',
            name='pydo device {}'.format(os.getpid())) as dev:
        handler = Handler(dev)
        if not os.path.isdir(os.path.dirname(args.path)):
            os.makedirs(os.path.dirname(args.path))
        async with await asyncio.start_unix_server(
                handler.handle, args.path) as server:
            try:
                handle_chown(args.path, args.owner)
                handle_chmod(args.path, args.permissions)
                await server.serve_forever()
            finally:
                if os.path.exists(args.path):
                    os.remove(args.path)

def launch()
    if os.environ.get('USER') == 'root':
    else:
        cmd = ['sudo', sys.executable, '-m', 'jhsiao.pydo.km._linux.daemon']
        sys.argv[1:]

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    p = argparse.ArgumentParser()
    p.add_argument('-l', '--loglevel', default='info', help='[name=]value', nargs='*')
    p.add_argument('-p', '--path', help='unix socket path', default='/run/pydo/socket', type=os.path.abspath)
    p.add_argument('-o', '--owner', help='user[:group] to chown as owner.')
    p.add_argument('-P', '--permissions', help='permissions', type=(lambda i: int(i, 8)))
    p.add_argument('-e', '--events', nargs='*')

    args = p.parse_args()
    handle_loglevels(args.loglevel)
    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        lg.info('server shutdown')
