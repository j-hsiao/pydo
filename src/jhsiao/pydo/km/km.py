"""Keyboard/mouse.

Handle raw keyboard/mouse actions.
"""
class Mouse(object):
    # On Arch Wayland, these correspond to: 1, 3, 2, 8, 9, 10, 11, 12
    alias = (
        ('left', 'right', 'middle'),
        ('up', 'down'),
    )
    button = {}
    def __init__(self, button=None):
        if button is not None:
            self.button = button
        for b in self.alias[0]:
            for action in self.alias[1]:
                self.button[b[0] + action[0]] = self.button.get(b + action)

    def __getattr__(self, attr):
        try:
            ret = self.button[attr]
        except KeyError:
            self.alias[attr]
        setattr(self, attr, ret)
        return ret

class Keyboard(object):
    keyup = 0
    keydown = 1
    alias = {
        '0': '_0',
        '1': '_1',
        '2': '_2',
        '3': '_3',
        '4': '_4',
        '5': '_5',
        '6': '_6',
        '7': '_7',
        '8': '_8',
        '9': '_9',
        'zero': '_0',
        'one': '_1',
        'two': '_2',
        'three': '_3',
        'four': '_4',
        'five': '_5',
        'six': '_6',
        'seven': '_7',
        'eight': '_8',
        'nine': '_9',
        '\x1b': 'escape',
        '\b': 'backspace',
        '\t': 'tab',
        '\r': 'return',
        '\n': 'return',
        'enter': 'return',
        '\\': 'backslash',
        '\'': 'apostrophe',
        ' ': 'space',
        '`': 'grave',
        '-': 'minus',
        '=': 'equal',
        '[': 'bracket_l',
        ']': 'bracket_r',
        ';': 'semicolon',
        ',': 'comma',
        '.': 'period',
        '/': 'slash',
    }
    key = {}
    def __init__(self, key=None):
        """Initialize Keyboard constants.

        key: keydict to use, else use class default.
        """
        if key is not None:
            self.key = key
        self.shift = {k: (False, v) for k, v in self.key.items()}
        for shift, raw in zip(
            'ABCDEFGHIJKLMNOPQRSTUVWXYZ~!@#$%^&*()_+{}|:"<>?',
            'abcdefghijklmnopqrstuvwxyz`1234567890-=[]\\;\',./',):
            self.shift[shift] = (True, self.key.get(self.alias.get(raw, raw)))
        for k, v in self.alias.items():
            self.key[k] = self.key.get(v)
            self.shift[k] = self.shift.get(v)

    def __getattr__(self, attr):
        try:
            ret = self.key[attr]
        except KeyError:
            raise AttributeError(attr)
        setattr(self, attr, ret)
        return ret


class KM(object):
    """Perform keyboard/mouse actions.

    `move`, `click`, `key` perform single actions.

    `cmove`, `cclick`, `ckey` compile multiple actions into a sequence.
    The sequences can be optionally concatenated and passed to run().

    Mouse and keyboard constants are stored in
    `self.m` and `self.k` respectively.
    """
    m = Mouse()
    k = Keyboard()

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
