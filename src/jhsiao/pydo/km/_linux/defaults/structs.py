import struct
class Struct(object):
    def __iter__(self):
        for count, atr in zip(self.nargs, self.attrs):
            if count > 1:
                yield from getattr(self, atr)
            else:
                yield getattr(self, atr)

    def __repr__(self):
        return type(self).__name__ + str({atr:getattr(self, atr) for atr in self.attrs})
    def __eq__(self, other):
        try:
            return all([myattr == oattr for myattr, oattr in zip(self, other)])
        except Exception:
            return False
    def __ne__(self, other):
        return not (self == other)

    def __call__(self, **kwargs):
        return type(self)(*[kwargs.get(atr, getattr(self, atr)) for atr in self.attrs])

    @classmethod
    def decode(cls, bytestr):
        tup = cls.fmt.unpack(bytestr)
        idx = 0
        args = []
        for tp, n in zip(cls.types, cls.nargs):
            if tp is bytes and n == 1:
                args.append(tup[idx].split(b'\0', 1)[0])
            else:
                args.append(tp(*tup[idx:idx+n]))
            idx += n
        return cls(*args)

    def encode(self):
        """Encode as a mutable buffer (bytearray)."""
        buf = bytearray(self.size)
        self.fmt.pack_into(buf, 0, *iter(self))
        return buf

    def pack_into(self, buf, offset=0):
        self.fmt.pack_into(buf, offset, *iter(self))


class input_id(Struct):
    types = [int, int, int, int]
    nargs = [1, 1, 1, 1]
    size = 8
    fmt = struct.Struct('HHHH')
    attrs = ['bustype', 'vendor', 'product', 'version']

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)

    def __init__(self, *args):
        """Initialize input_id

        Arguments: bustype, vendor, product, version
        """
        self.bustype, self.vendor, self.product, self.version = args
class uinput_setup(Struct):
    types = [input_id, bytes, int]
    nargs = [4, 1, 1]
    size = 92
    fmt = struct.Struct('HHHH80sI')
    attrs = ['id', 'name', 'ff_effects_max']

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)

    def __init__(self, *args):
        """Initialize uinput_setup

        Arguments: id, name, ff_effects_max
        """
        self.id, self.name, self.ff_effects_max = args
class input_absinfo(Struct):
    types = [int, int, int, int, int, int]
    nargs = [1, 1, 1, 1, 1, 1]
    size = 24
    fmt = struct.Struct('iiiiii')
    attrs = ['value', 'minimum', 'maximum', 'fuzz', 'flat', 'resolution']

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)

    def __init__(self, *args):
        """Initialize input_absinfo

        Arguments: value, minimum, maximum, fuzz, flat, resolution
        """
        self.value, self.minimum, self.maximum, self.fuzz, self.flat, self.resolution = args
class uinput_abs_setup(Struct):
    types = [int, input_absinfo]
    nargs = [1, 6]
    size = 28
    fmt = struct.Struct('Hxxiiiiii')
    attrs = ['code', 'absinfo']

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)

    def __init__(self, *args):
        """Initialize uinput_abs_setup

        Arguments: code, absinfo
        """
        self.code, self.absinfo = args
class uinput_user_dev(Struct):
    types = [bytes, input_id, int, list, list, list, list]
    nargs = [1, 4, 1, 64, 64, 64, 64]
    size = 1116
    fmt = struct.Struct('80sHHHHI64i64i64i64i')
    attrs = ['name', 'id', 'ff_effects_max', 'absmax', 'absmin', 'absfuzz', 'absflat']

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)

    def __init__(self, *args):
        """Initialize uinput_user_dev

        Arguments: name, id, ff_effects_max, absmax, absmin, absfuzz, absflat
        """
        self.name, self.id, self.ff_effects_max, self.absmax, self.absmin, self.absfuzz, self.absflat = args
class input_event(Struct):
    types = [int, int, int, int, int]
    nargs = [1, 1, 1, 1, 1]
    size = 24
    fmt = struct.Struct('llHHi')
    attrs = ['tv_sec', 'tv_usec', 'type', 'code', 'value']

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)

    def __init__(self, *args):
        """Initialize input_event

        Arguments: tv_sec, tv_usec, type, code, value
        """
        self.tv_sec, self.tv_usec, self.type, self.code, self.value = args

if __name__ == '__main__':
    cstr = bytes([0,0,1,0,2,0,3,0,104,101,108,108,111,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,0,0,0])
    pystruct = uinput_setup(input_id(0, 1, 2, 3), b'hello', 4)
    assert len(cstr) == uinput_setup.size, 'sizes do not match.'
    cstruct = uinput_setup.decode(cstr)
    assert pystruct == cstruct, 'Parse from c does not match manual initialization.'
    assert pystruct.encode() == cstr, 'Encode from py does not match c str.'
    newproduct = pystruct(name=b'something else')
    assert newproduct.id == pystruct.id
    assert newproduct.name == b'something else'
    assert newproduct.ff_effects_max == pystruct.ff_effects_max

    print('pass')

