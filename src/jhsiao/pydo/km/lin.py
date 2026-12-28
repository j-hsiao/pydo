import os
import socket
import time

from .km import Mouse, Keyboard, KM
from ._linux import input_event_codes as iec, input as ip, structs, uinput

class LinMouse(Mouse):
    """ydotool mouse constants.

    Undocumented -w|--wheel argument for mousemove.
    x = horizontal scroll (shift+scroll)
    y = vertical scroll
    positive/negative scrolls up/down
    """
    alias = (
        ('left', 'right', 'middle', 'side', 'extra', 'forward', 'back', 'task'),
        ('up', 'down'),
    )

    button = {
        k+d: structs.input_event(0, 0, iec.EV_KEY, code, value)
        for k, code in [
            (name, getattr(iec, 'BTN_'+name.upper()))
            for name in ('left', 'right', 'middle', 'side', 'extra', 'forward', 'back', 'task')]
        for d, value in {
            'down': 1,
            'up': 0,}.items()
    }
    wheels = (
        structs.input_event(0, 0, iec.EV_REL, iec.REL_WHEEL_HI_RES, 0),
        structs.input_event(0, 0, iec.EV_REL, iec.REL_HWHEEL_HI_RES, 0),
    )

class LinKeyboard(Keyboard):
    key = {
        k.split('_', 1)[1].lower(): getattr(iec, k)
        for k in dir(iec)
        if k.startswith('KEY_')
    }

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

    def __init__(self, path='/run/pydo/socket', **kwargs):
        """Initialize Ydotool.

        Start any required daemon-like processes etc.
        """
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.s.connect(path)

    def shutdown(self):
        """Stop any related daemon-like processes.

        If not called, then they will remain.  Other processes/instances
        will not need to start them.
        """

    def scroll(self, scrollv, scrollh=0):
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
