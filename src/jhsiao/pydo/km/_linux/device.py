import fcntl
import logging
import os
import re
import struct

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
        ignore = [pre+_ for _ in ('MAX', 'CNT', 'RESERVED')]
        for k in dir(iec):
            if k.startswith(pre) and k not in ignore:
                lst.append(k)
    evs.pop('BTN')
    return evs
_evs = _evs()

_rev = {
    getattr(iec, 'EV_'+name): {getattr(iec, codename): codename for codename in _evs[name]}
    for name in _evs
}
for _ in _evs:
    _rev[getattr(iec, 'EV_'+_)][''] = _


def umax(nbytes):
    """Maximum unsigned value given with `nbytes` bytes."""
    ret = 0
    fullbyte = (1 << structs.CHAR_BIT)-1
    for bt in range(nbytes):
        ret |= fullbyte << (bt*structs.CHAR_BIT)
    return ret

class Device(object):
    """Generate events."""
    MAX_AXIS = umax(
        struct.Struct(
            dict(zip(structs.input_absinfo.attrs, structs.input_absinfo.components))['maximum']
        ).size // 2)
    def __init__(self, *evs, **kwargs):
        """Initialize Device.

        evs: list of event types this device can create.
        kwargs: ev: codes
            codes: a regex pattern, comma-delimited codes, or seq of codes.
                   Codes may omit the ev prefix.
                   ex: key='a,b,c' to register KEY_A, KEY_B, KEY_C.
            name: name for the device
            vendorid: int
            productid: int
            productversion: int
        """
        self.f = None
        name = kwargs.pop('name', 'pydo virtual device')
        lg.info('Initialize device %s', name)
        self.vendorid = kwargs.pop('vendorid', 1)
        self.productid = kwargs.pop('productid', 1)
        self.productversion = kwargs.pop('productversion', 1)
        if isinstance(name, str):
            name = name.encode('utf-8')
        self.name = name
        if not kwargs and not evs:
            kwargs = dict(
                rel='^rel_[xy]$',
                abs='^abs_[xy]$',
                key=(
                    'esc,minus,equal,backspace,tab,leftbrace,rightbrace,enter'
                    ',leftctrl,semicolon,apostrophe,grave,leftshift,backslash'
                    ',comma,dot,slash,rightshift,leftalt,space,capslock,numlock'
                    ',scrolllock,rightctrl,rightalt,home,up,pageup,left,right,end'
                    ',down,pagedown,insert,delete',
                    '(?:^key_(?:[a-z0-9]|F[0-9]+|kp.+)$)'
                    '|(?:^btn_(?:left|right|middle|side|extra|forward|back|task)$)',
                ),
            )
        self.evs = {}
        for ev in evs:
            self.evs[ev.upper()] = _evs[ev.upper()]
        for ev, codes in kwargs.items():
            ev = ev.upper()
            if ev.startswith('EV_'):
                ev = ev[3:]
            self.evs[ev] = self._gather_codenames(ev, codes)
        fd = os.open('/dev/uinput', os.O_WRONLY)
        self.f = os.fdopen(fd, 'wb')
        for ev in self.evs:
            if 'FF' in ev:
                raise ValueError('Force feedback not implemented.')
        self.codes = {}
        for ev, codes in self.evs.items():
            lg.info('event: %s', ev)
            evtype = getattr(iec, 'EV_'+ev)
            if fcntl.ioctl(fd, uinput.UI_SET_EVBIT, evtype):
                lg.error('Failed to set event bit for EV_%s', ev)
                continue
            op = getattr(uinput, 'UI_SET_{}BIT'.format(ev))
            evcodes = set()
            for code in codes:
                lg.debug('  code: %s', code)
                evcode = getattr(iec, code)
                if fcntl.ioctl(fd, op, evcode):
                    lg.error('ioctl failed on code %s', code)
                else:
                    evcodes.add(evcode)
            self.codes[evtype] = evcodes
        setup = structs.uinput_setup(
            structs.input_id(
                ip.BUS_VIRTUAL,
                self.vendorid,
                self.productid,
                self.productversion),
            name,
            0
        )
        if iec.EV_ABS in self.codes:
            chosen = self.codes[iec.EV_ABS]
            axis_info = structs.input_absinfo(0, 0, self.MAX_AXIS, 0, 0, 10)
            for code in chosen:
                axis_setup = structs.uinput_abs_setup(code, axis_info)
                try:
                    if fcntl.ioctl(fd, uinput.UI_ABS_SETUP, axis_setup.encode()):
                        lg.error('Error setting axis for abs code %s', _rev[iec.EV_ABS][code])
                except Exception:
                    lg.exception('Error setting axis for abs code %s', _rev[iec.EV_ABS])

        fcntl.ioctl(fd, uinput.UI_DEV_SETUP, setup.encode())
        lg.info('Setup device %s', name)
        fcntl.ioctl(fd, uinput.UI_DEV_CREATE)
        lg.info('Create device %s', name)

    def _gather_codenames(self, ev, codes):
        """Gather code names for event name `ev`.

        ev: str, name of event type, no EV_ prefix.
        codes: regex string or comma-delimited names or list of names
            if code is not found, ev will be prefixed and searched again.

        Return a list of matching full code names.
        """
        if isinstance(codes, str):
            if ',' in codes:
                return self._gather_codenames(ev, [_.strip() for _ in codes.split(',')])
            pat = re.compile(codes.upper())
            ecodes = []
            for code in _evs[ev]:
                if pat.match(code):
                    ecodes.append(code)
            if not ecodes:
                lg.warning('No regex matches for code name %s', codes)
            return ecodes
        ecodes = []
        prefixes = ['', ev + '_']
        if ev == 'KEY':
            prefixes.append('BTN_')
        for code in codes:
            code = code.upper()
            for pre in prefixes:
                cand = pre+code
                if getattr(iec, cand, None) is None:
                    continue
                ecodes.append(cand)
                break
            else:
                ecodes.extend(self._gather_codenames(ev, code))
        return ecodes

    def __enter__(self):
        return self
    def __exit__(self, tp, exc, tb):
        self.close()
    def __del__(self):
        self.close()
    def close(self):
        if self.f is not None:
            try:
                fcntl.ioctl(self.f.fileno(), uinput.UI_DEV_DESTROY)
                lg.info('Destroy device %s', self.name)
            except Exception:
                lg.exception('UI_DEV_DESTROY failed.')
            try:
                self.f.close()
            except Exception:
                lg.exception('Close failed.')
            finally:
                self.f = None

    def generate(self, tp, code, val):
        """Generate an input_event with type, code, val.

        Various sources say that timestamp values don't matter because
        when writing events, they are ignored.
        """
        self.f.write(structs.input_event(0, 0, tp, code, val).encode())
        return self

    def write(self, data):
        """Write raw data."""
        self.f.write(data)
        return self

    def flush(self, data=structs.input_event(0, 0, iec.EV_SYN, iec.SYN_REPORT, 0).encode()):
        """Flush and syn_report"""
        self.f.write(data)
        self.f.flush()
        return self
