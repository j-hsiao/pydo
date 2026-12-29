import argparse
import asyncio
import grp
import logging
import os
import pwd
import subprocess as sp
import sys
import traceback

from . import input as ip, uinput, input_event_codes as iec, structs, device


lg = logging.getLogger(__name__)

class Handler(object):
    def __init__(self, dev):
        self.dev = dev

    async def handle(self, reader, writer):
        try:
            lg.info('new connection')
            ie = structs.input_event

            tcv = structs.input_event.substruct('type', 'code', 'value')

            SYNREPORT = (iec.EV_SYN, iec.SYN_REPORT, 0)
            while 1:
                raw = await reader(ie.size)
                assert len(raw) == ie.size
                subev = tcv.unpack(raw)
                lg.debug('Got event: %s', subev)
                if subev == SYNREPORT:
                    self.dev.flush()
                    continue
                tp, code, val = subev
                if code not in self.dev.codes.get(tp, ()):
                    message = 'Drop connection: bad input_event {}:{} {}'.format(
                        device._rev[tp][''], device._rev[tp][code], val)
                    lg.error(message)
                    writer.write(message.encode('utf-8'))
                    return
                if tp == iec.EV_KEY:
                    if val < 0 or 1 < val:
                        lg.error('Key value must be 0/1.')
                        writer.write(b'Key value must be 0 or 1.')
                        return
                elif tp == iec.EV_ABS:
                    if val < 0 or self.dev.MAX_AXIS < val:
                        message = 'ABS value must be from 0 to {}'.format(self.dev.MAX_AXIS)
                        lg.error(message)
                        writer.write(message.encode())
                        return
                self.dev.write(raw)
        except Exception:
            lg.exception('Error handling client')
            writer.write(b'\n')
            writer.write(traceback.format_exc().encode())
        finally:
            await writer.drain()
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
        lg.debug('%s: %s', name, lvl)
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

def launch(*args):
    """launch daemon.

    args: str args as would be on commandline.
    """
    if os.environ.get('USER') == 'root':
        cmd = [sys.executable, '-m', __name__]
        cmd.extend(args)
        return sp.Popen(
            cmd, start_new_session=True,
            stdin=sp.DEVNULL,
            stderr=sp.DEVNULL,
            stdout=sp.DEVNULL,
        )
    else:
        cmd = [
            'sudo', sys.executable, '-c',
            'from {} import launch; launch(*{}).wait()'.format(__name__, args)
        ]
        return sp.Popen(cmd)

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
