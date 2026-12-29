import logging
import sys

from jhsiao.pydo.km._linux import input_event_codes as iec
from jhsiao.pydo.km._linux import device
from jhsiao.pydo.km._linux.daemon import handle_loglevels

lg = logging.getLogger(__name__)

if __name__ == '__main__':
    import shlex
    import time
    import os
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('-l', '--loglevel', nargs='*', default=['debug'])
    args = p.parse_args()
    logging.basicConfig(level='WARNING', stream=sys.stderr)
    handle_loglevels(args.loglevel)
    lg.info('level: %s', logging.getLogger('jhsiao.pydo').level)

    with device.Device(
        # key='(?:^key_.*$)|(?:^btn_(?:left|right|middle)$)',
        # rel='x,y,wheel,hwheel',
        # abs='x,y,z'
    ) as dev:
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
                elif cmd[0] == 'jump':
                    x, y = map(int, cmd[1:])
                    dev.generate(
                        iec.EV_ABS, iec.ABS_X, x).generate(
                        iec.EV_ABS, iec.ABS_Y, y).flush()
                elif cmd[0] == 'type':
                    for kname in cmd[1:]:
                        keycode = getattr(iec, 'KEY_'+kname.upper())
                        dev.generate(iec.EV_KEY, keycode, 1).flush()
                        time.sleep(0.05)
                        dev.generate(iec.EV_KEY, keycode, 0).flush()
                        time.sleep(0.2)
                elif cmd[0] == 'move':
                    reps, dx, dy = map(int, cmd[1:])
                    for i in range(reps):
                        print(i, end='\r')
                        dev.generate(
                            iec.EV_REL, iec.REL_X, dx).generate(
                            iec.EV_REL, iec.REL_Y, dy).flush()
                        time.sleep(0.01)
                else:
                    lg.error('Unknown command %s', cmd[0])
                    print('click | jump x y | type keyname... | move rep dx dy')
            except Exception:
                lg.exception('Error.')
                print('click | jump x y | type keyname... | move rep dx dy')
