import os
import shlex
import subprocess
import time

from .km import Mouse, Keyboard, KM

ydotool_socket = '/run/pydo/ydo'
ydotool_pid = '/run/pydo/'

def daemon(dname='/run/pydo'):
    p = subprocess.Popen(
        ['sudo', 'bash'],
        start_new_session=True,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        # stderr=subprocess.DEVNULL,
    )
    dname = os.path.abspath(dname)
    p.stdin.write('dname={}\n'.format(dname).encode())
    p.stdin.write(rb'''
        [[ -d "${dname}" ]] || mkdir "${dname}"
        if [[ -f "${dname}/pid" ]] \
            && read -r pid <"${dname}/pid" \
            && kill -0 $pid
        then
            exit
        else
            echo $$ >"${dname}/pid"
            exec ydotoold -p "${dname}/socket" -P 0622 > /dev/null 2>&1 </dev/null
        fi
        ''')
    p.stdin.flush()
    p.stdin.close()
    sockfile = os.path.join(dname, 'socket')
    p.stdout.readline()
    p.stdout.close()
    while p.poll() is None and not os.path.exists(sockfile):
        time.sleep(1)
    return p


class LinMouse(Mouse):
    """ydotool mouse constants.

    Undocumented -w|--wheel argument for mousemove.
    x = horizontal scroll (shift+scroll)
    y = vertical scroll
    positive/negative scrolls up/down
    """
    alias = (
        ('left', 'right', 'middle', 'side', 'extr', 'forward', 'back', 'task', 'wheel', 'hwheel'),
        ('up', 'down'),
    )

    button = {
        k+d: '0x{:x}'.format(v1|v2)
        for k, v1 in {
            'left': 0x00,
            'right': 0x01,
            'middle': 0x02,
            'side': 0x03,
            'extr': 0x04,
            'forward': 0x05,
            'back': 0x06,
            'task': 0x07,}.items()
        for d, v2 in {
            'down': 0x40,
            'up': 0x80,}.items()
    }
    wheelup = ('mousemove', '-w', '--', 0, 1)
    wheeldown = ('mousemove', '-w', '--', 0, -1)
    hwheelup = ('mousemove', '-w', '--', 1, 0)
    hwheeldown = ('mousemove', '-w', '--', -1, 0)

class LinKeyboard(Keyboard):
    pass

class LinKM(KM):
    """Perform keyboard/mouse actions.

    `move`, `click`, `key` perform single actions.

    `cmove`, `cclick`, `ckey` compile multiple actions into a sequence.
    The sequences can be optionally concatenated and passed to run().

    Mouse and keyboard constants are stored in
    `self.m` and `self.k` respectively.
    """
    m = LinMouse()
    k = LinKeyboard()


    def __init__(self, *args, **kwargs):
        """Initialize Ydotool.

        Start any required daemon-like processes etc.
        """
        pass

    def shutdown(self):
        """Stop any related daemon-like processes.

        If not called, then they will remain.  Other processes/instances
        will not need to start them.
        """
        pass

    def scroll(self, val):
        raise NotImplementedError
    def move(self, x, y, absolute=True):
        """Move mouse by x,y.

        If absolute, move to x,y.  This might fail if mouse acceleration is on.
        """
        raise NotImplementedError
    def click(self, button):
        """A single mouse-button action."""
        raise NotImplementedError
    def key(self, key):
        """A single keyboard action."""
        raise NotImplementedError

    def cmove(self, *coordinates, absolute=True):
        """Compile mouse motions to implementation-specific sequence.

        coordinates: seq of (x, y[, delay=0]): int coordinate pairs and
            optional delay (msec) before action.
        absolute=True: bool, x,y are absolute coordinates

        NOTE: If mouse acceleration is on, then absolute motions might
        fail to result in the actual desired coordinates.
        """
        raise NotImplementedError

    def cclick(self, *clicks, **kwargs):
        """Compile clicks into implementation-specific sequence.

        clicks: seq of (button[, action=updown[, delay=25]]):
            mouse button, optional action (defaults to up then down),
            and optional delay (msec) before each individual action action.
        kwargs:
            repeat=1: int, number of times to perform the clicks.
        """
        raise NotImplementedError

    def ckey(self, *keys, **kwargs):
        """Compile keypresses into implementation-specific sequence.

        Same as click except keypresses.
        """
        raise NotImplementedError

    def run(self, *actions):
        """Run compiled actions."""
        raise NotImplementedError
