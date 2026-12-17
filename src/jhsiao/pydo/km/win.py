import ctypes

from .km import Mouse, Keyboard, KM

class WinMouse(Mouse):
    """Constants from https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-mouse_event"""
    alias = (
        ('left', 'right', 'middle', 'forward', 'back', 'wheel', 'hweel'),
        ('up', 'down'),
    )
    xbutton1 = 0x0001
    xbutton2 = 0x0002
    wheeldelta = 120
    move = 0x0001
    absolute = 0x8000
    absmove = absolute | move
    button = {
        'leftdown': (0x0002, 0),
        'leftup': (0x0004, 0),
        'rightdown': (0x0008, 0),
        'rightup': (0x0010, 0),
        'middledown': (0x0020, 0),
        'middleup': (0x0040, 0),

        # wheeldown = mouse scroll up/down
        # hwheeldown = mouse scroll left/right
        # 120 = 1 scroll tick
        'wheeldown': (0x0800, -wheeldelta),
        'wheelup': (0x0800, wheeldelta),
        'hwheeldown': (0x1000, -wheeldelta),
        'hwheelup': (0x1000, wheeldelta),

        # These are xdown/xup with data arg
        # these seem to be effectively
        # forward/backward mouse buttons like forward/backward in a browser.
        'backdown': (0x0080, xbutton1),
        'backup': (0x0100, xbutton1),
        'forwarddown': (0x0080, xbutton2),
        'forwardup': (0x0100, xbutton2),
    }

class WinKeyboard(Keyboard):
    """Constants from https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes"""
    keydown = 0x0000
    keyup = 0x0002
    key = {
        '_0': 0x30, #	0 key
        '_1': 0x31, #	1 key
        '_2': 0x32, #	2 key
        '_3': 0x33, #	3 key
        '_4': 0x34, #	4 key
        '_5': 0x35, #	5 key
        '_6': 0x36, #	6 key
        '_7': 0x37, #	7 key
        '_8': 0x38, #	8 key
        '_9': 0x39, #	9 key
        'a': 0x41, #	A key
        'b': 0x42, #	B key
        'c': 0x43, #	C key
        'd': 0x44, #	D key
        'e': 0x45, #	E key
        'f': 0x46, #	F key
        'g': 0x47, #	G key
        'h': 0x48, #	H key
        'i': 0x49, #	I key
        'j': 0x4A, #	J key
        'k': 0x4B, #	K key
        'l': 0x4C, #	L key
        'm': 0x4D, #	M key
        'n': 0x4E, #	N key
        'o': 0x4F, #	O key
        'p': 0x50, #	P key
        'q': 0x51, #	Q key
        'r': 0x52, #	R key
        's': 0x53, #	S key
        't': 0x54, #	T key
        'u': 0x55, #	U key
        'v': 0x56, #	V key
        'w': 0x57, #	W key
        'x': 0x58, #	X key
        'y': 0x59, #	Y key
        'z': 0x5A, #	Z key
        'space': 0x20, #	Spacebar key
        'grave': 0xC0, #	It can vary by keyboard. For the US ANSI keyboard, the Grave Accent and Tilde key
        'minus': 0xBD, #	For any country/region, the Dash and Underscore key
        'equal': 0xBB, #	For any country/region, the Equals and Plus key
        'bracket_l': 0xDB, #	It can vary by keyboard. For the US ANSI keyboard, the Left Brace key
        'bracket_r': 0xDD, #	It can vary by keyboard. For the US ANSI keyboard, the Right Brace key
        'backslash': 0xDC, #	It can vary by keyboard. For the US ANSI keyboard, the Backslash and Pipe key
        'vk_oem_102': 0xE2, #	It can vary by keyboard. For the European ISO keyboard, the Backslash and Pipe key
        'semicolon': 0xBA, #	It can vary by keyboard. For the US ANSI keyboard , the Semiсolon and Colon key
        'apostrophe': 0xDE, #	It can vary by keyboard. For the US ANSI keyboard, the Apostrophe and Double Quotation Mark key
        'comma': 0xBC, #	For any country/region, the Comma and Less Than key
        'period': 0xBE, #	For any country/region, the Period and Greater Than key
        'slash': 0xBF, #	It can vary by keyboard. For the US ANSI keyboard, the Forward Slash and Question Mark key
        'f1': 0x70, #	F1 key
        'f2': 0x71, #	F2 key
        'f3': 0x72, #	F3 key
        'f4': 0x73, #	F4 key
        'f5': 0x74, #	F5 key
        'f6': 0x75, #	F6 key
        'f7': 0x76, #	F7 key
        'f8': 0x77, #	F8 key
        'f9': 0x78, #	F9 key
        'f10': 0x79, #	F10 key
        'f11': 0x7a, #	F11 key
        'f12': 0x7b, #	F12 key
        'f13': 0x7c, #	F13 key
        'f14': 0x7d, #	F14 key
        'f15': 0x7e, #	F15 key
        'f16': 0x7f, #	F16 key
        'f17': 0x80, #	F17 key
        'f18': 0x81, #	F18 key
        'f19': 0x82, #	F19 key
        'f20': 0x83, #	F20 key
        'f21': 0x84, #	F21 key
        'f22': 0x85, #	F22 key
        'f23': 0x86, #	F23 key
        'f24': 0x87, #	F24 key
        'escape': 0x1B, #	Esc key
        'backspace': 0x08, #	Backspace key
        'return': 0x0D, #	Enter key
        'insert': 0x2D, #	Insert key
        'home': 0x24, #	Home key
        'prior': 0x21, #	Page up key
        'delete': 0x2E, #	Delete key
        'end': 0x23, #	End key
        'next': 0x22, #	Page down key
        'tab': 0x09, #	Tab key
        'caps_lock': 0x14, #	Caps lock key
        'scroll_lock': 0x91, #	Scroll lock key
        'num_lock': 0x90, #	Num lock key
        'pause': 0xB3, #	Play/Pause Media key
        'super_l': 0x5B, #	Left Windows logo key
        'super_r': 0x5C, #	Right Windows logo key
        'alt_l': 0xA4, #	Left Alt key
        'alt_r': 0xA5, #	Right Alt key
        'shift_l': 0xA0, #	Left Shift key
        'shift_r': 0xA1, #	Right Shift key
        'control_l': 0xA2, #	Left Ctrl key
        'control_r': 0xA3, #	Right Ctrl key
        'shift': 0x10, #	Shift key (for use with keystate?)
        'control': 0x11, #	Ctrl key (for use with keystate?)
        'alt': 0x12, #	Alt key (for use with keystate?)
        'up': 0x26, #	Up arrow key
        'left': 0x25, #	Left arrow key
        'down': 0x28, #	Down arrow key
        'right': 0x27, #	Right arrow key
        'printscreen': 0x2C, #	Print screen key
        'kp_0': 0x60, #	Numeric keypad 0 key
        'kp_1': 0x61, #	Numeric keypad 1 key
        'kp_2': 0x62, #	Numeric keypad 2 key
        'kp_3': 0x63, #	Numeric keypad 3 key
        'kp_4': 0x64, #	Numeric keypad 4 key
        'kp_5': 0x65, #	Numeric keypad 5 key
        'kp_6': 0x66, #	Numeric keypad 6 key
        'kp_7': 0x67, #	Numeric keypad 7 key
        'kp_8': 0x68, #	Numeric keypad 8 key
        'kp_9': 0x69, #	Numeric keypad 9 key
        'kp_asterisk': 0x6A, #	Multiply key
        'kp_plus': 0x6B, #	Add key
        'kp_minus': 0x6D, #	Subtract key
        'kp_period': 0x6E, #	Decimal key
        'kp_slash': 0x6F, #	Divide key

        'vk_separator': 0x6C, #	Separator key
        'vk_lbutton': 0x01, #	Left mouse button
        'vk_rbutton': 0x02, #	Right mouse button
        'vk_cancel': 0x03, #	Control-break processing
        'vk_mbutton': 0x04, #	Middle mouse button
        'vk_xbutton1': 0x05, #	X1 mouse button
        'vk_xbutton2': 0x06, #	X2 mouse button
        # 	# 0x07	Reserved
        # 	# 0x0A-0B	Reserved
        'vk_clear': 0x0C, #	Clear key
        # 	# 0x0E-0F	Unassigned
        'vk_pause': 0x13, #	Pause key
        'vk_kana': 0x15, #	IME Kana mode
        'vk_hangul': 0x15, #	IME Hangul mode
        'vk_ime_on': 0x16, #	IME On
        'vk_junja': 0x17, #	IME Junja mode
        'vk_final': 0x18, #	IME final mode
        'vk_hanja': 0x19, #	IME Hanja mode
        'vk_kanji': 0x19, #	IME Kanji mode
        'vk_ime_off': 0x1A, #	IME Off
        'vk_convert': 0x1C, #	IME convert
        'vk_nonconvert': 0x1D, #	IME nonconvert
        'vk_accept': 0x1E, #	IME accept
        'vk_modechange': 0x1F, #	IME mode change request
        'vk_select': 0x29, #	Select key
        'vk_print': 0x2A, #	Print key
        'vk_execute': 0x2B, #	Execute key
        'vk_help': 0x2F, #	Help key
        # 0x3A-40	Undefined
        'vk_apps': 0x5D, #	Application key
        # 0x5E	Reserved
        'vk_sleep': 0x5F, #	Computer Sleep key
        # 0x88-8F	Reserved
        # 0x92-96	OEM specific
        # 0x97-9F	Unassigned
        'vk_browser_back': 0xA6, #	Browser Back key
        'vk_browser_forward': 0xA7, #	Browser Forward key
        'vk_browser_refresh': 0xA8, #	Browser Refresh key
        'vk_browser_stop': 0xA9, #	Browser Stop key
        'vk_browser_search': 0xAA, #	Browser Search key
        'vk_browser_favorites': 0xAB, #	Browser Favorites key
        'vk_browser_home': 0xAC, #	Browser Start and Home key
        'vk_volume_mute': 0xAD, #	Volume Mute key
        'vk_volume_down': 0xAE, #	Volume Down key
        'vk_volume_up': 0xAF, #	Volume Up key
        'vk_media_next_track': 0xB0, #	Next Track key
        'vk_media_prev_track': 0xB1, #	Previous Track key
        'vk_media_stop': 0xB2, #	Stop Media key
        'vk_launch_mail': 0xB4, #	Start Mail key
        'vk_launch_media_select': 0xB5, #	Select Media key
        'vk_launch_app1': 0xB6, #	Start Application 1 key
        'vk_launch_app2': 0xB7, #	Start Application 2 key
        # 0xB8-B9	Reserved
        # 0xC1-C2	Reserved
        'vk_gamepad_a': 0xC3, #	Gamepad A button
        'vk_gamepad_b': 0xC4, #	Gamepad B button
        'vk_gamepad_x': 0xC5, #	Gamepad X button
        'vk_gamepad_y': 0xC6, #	Gamepad Y button
        'vk_gamepad_right_shoulder': 0xC7, #	Gamepad Right Shoulder button
        'vk_gamepad_left_shoulder': 0xC8, #	Gamepad Left Shoulder button
        'vk_gamepad_left_trigger': 0xC9, #	Gamepad Left Trigger button
        'vk_gamepad_right_trigger': 0xCA, #	Gamepad Right Trigger button
        'vk_gamepad_dpad_up': 0xCB, #	Gamepad D-pad Up button
        'vk_gamepad_dpad_down': 0xCC, #	Gamepad D-pad Down button
        'vk_gamepad_dpad_left': 0xCD, #	Gamepad D-pad Left button
        'vk_gamepad_dpad_right': 0xCE, #	Gamepad D-pad Right button
        'vk_gamepad_menu': 0xCF, #	Gamepad Menu/Start button
        'vk_gamepad_view': 0xD0, #	Gamepad View/Back button
        'vk_gamepad_left_thumbstick_button': 0xD1, #	Gamepad Left Thumbstick button
        'vk_gamepad_right_thumbstick_button': 0xD2, #	Gamepad Right Thumbstick button
        'vk_gamepad_left_thumbstick_up': 0xD3, #	Gamepad Left Thumbstick up
        'vk_gamepad_left_thumbstick_down': 0xD4, #	Gamepad Left Thumbstick down
        'vk_gamepad_left_thumbstick_right': 0xD5, #	Gamepad Left Thumbstick right
        'vk_gamepad_left_thumbstick_left': 0xD6, #	Gamepad Left Thumbstick left
        'vk_gamepad_right_thumbstick_up': 0xD7, #	Gamepad Right Thumbstick up
        'vk_gamepad_right_thumbstick_down': 0xD8, #	Gamepad Right Thumbstick down
        'vk_gamepad_right_thumbstick_right': 0xD9, #	Gamepad Right Thumbstick right
        'vk_gamepad_right_thumbstick_left': 0xDA, #	Gamepad Right Thumbstick left
        'vk_oem_8': 0xDF, #	It can vary by keyboard. For the Canadian CSA keyboard, the Right Ctrl key
        # 0xE0	Reserved
        # 0xE1	OEM specific
        # 0xE3-E4	OEM specific
        'vk_processkey': 0xE5, #	IME PROCESS key
        # 0xE6	OEM specific
        'vk_packet': 0xE7, #	Used to pass Unicode characters as if they were keystrokes. The VK_PACKET key is the low word of a 32-bit Virtual Key value used for non-keyboard input methods. For more information, see Remark in KEYBDINPUT, SendInput, WM_KEYDOWN, and WM_KEYUP
        # 0xE8	Unassigned
        # 0xE9-F5	OEM specific
        'vk_attn': 0xF6, #	Attn key
        'vk_crsel': 0xF7, #	CrSel key
        'vk_exsel': 0xF8, #	ExSel key
        'vk_ereof': 0xF9, #	Erase EOF key
        'vk_play': 0xFA, #	Play key
        'vk_zoom': 0xFB, #	Zoom key
        'vk_noname': 0xFC, #	Reserved
        'vk_pa1': 0xFD, #	PA1 key
        'vk_oem_clear': 0xFE, #	Clear key
    }

class WinKM(KM):
    m = WinMouse()
    k = WinKeyboard()

    def move(self, x, y, absolute=True):
        """Move mouse by x,y.

        If absolute, move to x,y.  This might fail if mouse acceleration is on.
        """
        if absolute:
            w = ctypes.windll.user32.GetSystemMetrics(0)
            h = ctypes.windll.user32.GetSystemMetrics(1)
            # windows absolute coord api takes a value
            # scaling screenspace to 0 - 0xFFFF
            nx = (min(max(0, x), w-1)*0x10000 + 0x8000) // w
            ny = (min(max(0, y), h-1)*0x10000 + 0x8000) // h
            ctypes.windll.user32.mouse_event(self.m.absmove, nx, ny, 0, 0)
        else:
            ctypes.windll.user32.mouse_event(self.m.move, x, y, 0, 0)

    def scroll(self, scroll):
        ctypes.windll.user32.mouse_event(scroll[0], 0, 0, scroll[1], 0)

    def click(self, button):
        """A single mouse-button action."""
        ctypes.windll.user32.mouse_event(button[0], 0, 0, button[1], 0)

    def key(self, key):
        """A single keyboard action.

        key: (key, self.k.keyup|keydown)
        """
        ctypes.windll.user32.keybd_event(key[0], 0, key[1], 0)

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
