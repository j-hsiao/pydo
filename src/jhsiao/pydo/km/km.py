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
        '_0': '0',
        '_1': '1',
        '_2': '2',
        '_3': '3',
        '_4': '4',
        '_5': '5',
        '_6': '6',
        '_7': '7',
        '_8': '8',
        '_9': '9',
        'kp_0': 'kp0',
        'kp_1': 'kp1',
        'kp_2': 'kp2',
        'kp_3': 'kp3',
        'kp_4': 'kp4',
        'kp_5': 'kp5',
        'kp_6': 'kp6',
        'kp_7': 'kp7',
        'kp_8': 'kp8',
        'kp_9': 'kp9',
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
        '\x1b': 'esc',
        'escape': 'esc',
        '\b': 'backspace',
        '\t': 'tab',
        '\r': 'enter',
        '\n': 'enter',
        'return': 'enter',
        '\\': 'backslash',
        '\'': 'apostrophe',
        ' ': 'space',
        '`': 'grave',
        '-': 'minus',
        '=': 'equal',
        '[': 'leftbrace',
        ']': 'rightbrace',
        'brace_l': 'leftbrace',
        'brace_r': 'rightbrace',
        'control': 'leftcontrol',
        'control_l': 'leftcontrol',
        'control_r': 'rightcontrol',
        'ctrl': 'leftcontrol',
        'ctrl_l': 'leftcontrol',
        'ctrl_r': 'rightcontrol',
        'alt': 'leftalt',
        'alt_l': 'leftalt',
        'alt_r': 'rightalt',
        'shift': 'leftshift',
        'shift_l': 'leftshift',
        'shift_r': 'rightshift',
        'bracel': 'leftbrace',
        'bracer': 'rightbrace',
        'controll': 'leftcontrol',
        'controlr': 'rightcontrol',
        'ctrll': 'leftcontrol',
        'ctrlr': 'rightcontrol',
        'altl': 'leftalt',
        'altr': 'rightalt',
        'shiftl': 'leftshift',
        'shiftr': 'rightshift',
        ';': 'semicolon',
        ',': 'comma',
        '.': 'dot',
        'period': 'dot',
        '/': 'slash',
        'kp_asterisk': 'kpasterisk',
        'kp_plus': 'kpplus',
        'kp_minus': 'kpminus',
        'kp_period': 'kpdot',
        'kp_dot': 'kpdot',
        'kp_slash': 'kpslash',
        'caps_lock': 'capslock',
        'scroll_lock': 'scrolllock',
        'num_lock': 'numlock',
        'prior': 'pageup',
        'page_up': 'pageup',
        'next': 'pagedown',
        'page_down': 'pagedown',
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

    def __get_item__(self, k):
        return self.key[k]
    def __call__(self, k):
        return self.shift[k]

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
