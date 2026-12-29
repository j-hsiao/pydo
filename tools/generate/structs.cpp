#include <climits>
#include <cstddef>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <utility>

#include <linux/uinput.h>
#include <linux/input.h>

std::size_t padtil(std::size_t start, std::size_t stop) {
	while (start < stop) {
		std::cout << 'x';
		++start;
	}
	return stop;
}

template<class T> struct Code {};
template<> struct Code<char> { static constexpr const char * const name = "int"; static constexpr char value = 'c'; };
template<> struct Code<signed char> { static constexpr const char * const name = "int"; static constexpr char value = 'b'; };
template<> struct Code<unsigned char> { static constexpr const char * const name = "int"; static constexpr char value = 'B'; };
template<> struct Code<bool> { static constexpr const char * const name = "int"; static constexpr char value = '?'; };
template<> struct Code<short> { static constexpr const char * const name = "int"; static constexpr char value = 'h'; };
template<> struct Code<unsigned short> { static constexpr const char * const name = "int"; static constexpr char value = 'H'; };
template<> struct Code<int> { static constexpr const char * const name = "int"; static constexpr char value = 'i'; };
template<> struct Code<unsigned int> { static constexpr const char * const name = "int"; static constexpr char value = 'I'; };
template<> struct Code<long> { static constexpr const char * const name = "int"; static constexpr char value = 'l'; };
template<> struct Code<unsigned long> { static constexpr const char * const name = "int"; static constexpr char value = 'L'; };
template<> struct Code<long long> { static constexpr const char * const name = "int"; static constexpr char value = 'q'; };
template<> struct Code<unsigned long long> { static constexpr const char * const name = "int"; static constexpr char value = 'Q'; };
//template<> struct Code<std::ssize_t> { static constexpr const char * const name = "int"; static constexpr char value = 'n'; };
//template<> struct Code<std::size_t> { static constexpr const char * const name = "int"; static constexpr char value = 'N'; };
//template<> struct Code<> { static constexpr char value = 'e'; };
template<> struct Code<float> { static constexpr const char * const name = "float"; static constexpr char value = 'f'; };
template<> struct Code<double> { static constexpr const char * const name = "float"; static constexpr char value = 'd'; };
//template<> struct Code<float complex> { static constexpr const char * const value = "Zf;" };
//template<> struct Code<double complex> { static constexpr const char * const value = "Zd"; };
//template<> struct Code<char*> { static constexpr char value = 's'; };
//template<> struct Code<char*> { static constexpr char value = 'p'; };
//template<> struct Code<void*> { static constexpr char value = 'P'; };

template<class T>
struct Struct {
	static constexpr int nargs = 1;
	static constexpr auto name = Code<T>::name;
	static constexpr std::size_t size = sizeof(T);
	static void print() {
		std::cout << Code<T>::value;
	}
};

template<class T, int N>
struct Struct<T[N]> {
	static constexpr int nargs = N;
	static constexpr auto name = "list";
	static constexpr std::size_t size = sizeof(T[N]);
	static void print() {
		std::cout << N;
		Struct<T>::print();
	}
};


template<int N>
struct Struct<char[N]> {
	static constexpr int nargs = 1;
	static constexpr auto name = "bytes";
	static constexpr std::size_t size = sizeof(char[N]);
	static void print() {
		std::cout << N << 's';
	}
};

template<class T, std::size_t moffset>
struct Member: public Struct<T> {
	static constexpr std::size_t offset = moffset;
};

template<class T> struct PyAttrList { const char *prefix; const char *suffix;};
template<class T>
std::ostream& operator<<(std::ostream &o, const PyAttrList<T> &x) {
	for (std::size_t i=0; i<sizeof(T::attrs)/sizeof(T::attrs[0]); ++i) {
		if (i) { o << ", "; }
		o << x.prefix << T::attrs[i] << x.suffix;
	}
	return o;
}

template<class...Member> struct PyAttrTypes {};
template<class T>
std::ostream& operator<<(std::ostream &o, const PyAttrTypes<T> &x)
{
	o << T::name;
	return o;
}
template<class T, class...Member>
std::ostream& operator<<(std::ostream &o, const PyAttrTypes<T, Member...> &x)
{
	o << T::name << ", " << PyAttrTypes<Member...>{};
	return o;
}

template<class...Member> struct PyAttrNargs {};
template<class T>
std::ostream& operator<<(std::ostream &o, const PyAttrNargs<T> &x)
{
	o << T::nargs;
	return o;
}
template<class T, class...Member>
std::ostream& operator<<(std::ostream &o, const PyAttrNargs<T, Member...> &x)
{
	o << T::nargs << ", " << PyAttrNargs<Member...>{};
	return o;
}

template<class Derived, class T, class...Member>
struct Nested {
	static constexpr std::size_t size = sizeof(T);
	static void print() { pprint(0, Member{}...); }
	static void cprint() { cpprint(Member{}...); }

	static void py() {

		std::cout
			<< "class " << Derived::name << R"M((Struct):
    types = [)M" << PyAttrTypes<Member...>{} << R"M(]
    nargs = [)M" << PyAttrNargs<Member...>{} << R"M(]
    size = )M" << sizeof(T) << R"M(
    components = [)M"; cprint(); std::cout << R"M(]
    fmt = struct.Struct('@)M"; print(); std::cout << R"M(')
    offsets = [)M"; poffset(Member{}...); std::cout << R"M(]
    attrs = [)M" << PyAttrList<Derived>{"'", "'"} << R"M(]

    assert size == fmt.size, 'Struct size and C size do not match {} vs {}.'.format(fmt.size, size)
    assert all(['.' not in _ for _ in attrs])

    def __init__(self, *args):
        """Initialize )M" << Derived::name << R"M(

        Arguments: )M" << PyAttrList<Derived>{"", ""} << R"M(
        """
        )M" << PyAttrList<Derived>{"self.", ""} << " = args\n";
	}

	private:
		template<class V>
		static void poffset(V &&v) { std::cout << V::offset; }
		template<class V, class...Rem>
		static void poffset(V &&v, Rem&&...rem) {
			std::cout << V::offset << ", ";
			poffset(std::forward<Rem>(rem)...);
		}

		template<class V>
		static void pprint(std::size_t offset, V&&v) {
			if (offset > V::offset) {
				throw std::logic_error("Initial offset is already past member offset.");
			}
			padtil(offset, V::offset);
			static_assert(V::offset + V::size <= sizeof(T), "Members exceed type size.");
			V::print();
			padtil(V::offset+V::size, sizeof(T));
		}
		template<class V, class...Rem>
		static void pprint(std::size_t offset, V&&v, Rem&&...rem) {
			if (offset > V::offset) {
				throw std::logic_error("Initial offset is already past member offset.");
			}
			padtil(offset, V::offset);
			V::print();
			pprint(V::offset + V::size, std::forward<Rem>(rem)...);
		}

		template<class V>
		static void cpprint(V&&v) {
			std::cout << "'"; V::print(); std::cout << "'";
		}
		template<class V, class...Rem>
		static void cpprint(V&&v, Rem&&...rem) {
			cpprint(std::forward<V>(v));
			std::cout << ", ";
			cpprint(std::forward<Rem>(rem)...);
		}
};

#define MEMBER1(tp, mem) Member<decltype(tp::mem), offsetof(tp, mem)>
#define MEMBER2(tp, a, b) MEMBER1(tp, a), MEMBER1(tp, b)
#define MEMBER3(tp, a, ...) MEMBER1(tp, a), MEMBER2(tp, __VA_ARGS__)
#define MEMBER4(tp, a, ...) MEMBER1(tp, a), MEMBER3(tp, __VA_ARGS__)
#define MEMBER5(tp, a, ...) MEMBER1(tp, a), MEMBER4(tp, __VA_ARGS__)
#define MEMBER6(tp, a, ...) MEMBER1(tp, a), MEMBER5(tp, __VA_ARGS__)
#define MEMBER7(tp, a, ...) MEMBER1(tp, a), MEMBER6(tp, __VA_ARGS__)


#define SATTR1(a)  #a
#define SATTR2(a, ...) SATTR1(a), SATTR1(__VA_ARGS__)
#define SATTR3(a, ...) SATTR1(a), SATTR2(__VA_ARGS__)
#define SATTR4(a, ...) SATTR1(a), SATTR3(__VA_ARGS__)
#define SATTR5(a, ...) SATTR1(a), SATTR4(__VA_ARGS__)
#define SATTR6(a, ...) SATTR1(a), SATTR5(__VA_ARGS__)
#define SATTR7(a, ...) SATTR1(a), SATTR6(__VA_ARGS__)

#define STR(...) #__VA_ARGS__

#define MKSTRUCT(tp, n, ...) \
	template<> struct Struct<tp>: public Nested<Struct<tp>, tp, MEMBER##n(tp, __VA_ARGS__)> { \
		static constexpr int nargs = n; \
		static constexpr const char * const name = #tp; \
		static const char * const attrs[]; \
	}; \
	const char * const Struct<tp>::attrs[] = {SATTR##n(__VA_ARGS__)};


struct Dummy { int a; char b; int c; char d; };
struct Dummy2 { Dummy a; char x, y, z; };

MKSTRUCT(Dummy, 4, a, b, c, d)
MKSTRUCT(Dummy2, 4, a, x, y, z)
MKSTRUCT(input_id, 4, bustype, vendor, product, version)
MKSTRUCT(uinput_setup, 3, id, name, ff_effects_max)
MKSTRUCT(input_absinfo, 6, value, minimum, maximum, fuzz, flat, resolution)
MKSTRUCT(uinput_abs_setup, 2, code, absinfo)
MKSTRUCT(uinput_user_dev, 7, name, id, ff_effects_max, absmax, absmin, absfuzz, absflat)

// input_event seems like it sometimes
// input_event_[u]sec members are macros
// so the attr name gets expanded wrong in the macro
// manually define this class.
template<> struct Struct<input_event>: public Nested<Struct<input_event>, input_event,
	MEMBER5(input_event, input_event_sec, input_event_usec, type, code, value)> { \
	static constexpr int nargs = 5; \
	static constexpr const char * const name = "input_event"; \
	static const char * const attrs[]; \
}; \
const char * const Struct<input_event>::attrs[] = {
	"sec",
	"usec",
	"type",
	"code",
	"value"
};

template<class T>
void printbytes(const T &x) {
	const char *c = reinterpret_cast<const char*>(&x);
	const char * lut = "0123456789abcdef";
	std::cout << "bytes([";
	for (std::size_t i=0; i<sizeof(T); ++i) {
		if (i) { std::cout << ","; }
		std::cout << static_cast<int>(c[i]);
	}
	std::cout << "])";
}


int main(int argc, char *argv[]) {
	std::cout << R"M(import struct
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
    def substruct(cls, *names, **kwargs):
        """Return a struct.Struct to parse only the named attrs.

        kwargs:
            offset: bool=False, return (offset, struct).  Otherwise, the
                    offset will be part of the struct as initial padding.
        """
        nameidx = 0
        components = ['@']
        pos = 0
        it = zip(cls.attrs, cls.components, cls.offsets)
        for name in names:
            for nm, fmt, off in it:
                if name == nm:
                    if pos:
                        components.append('{}x'.format(off - pos))
                    else:
                        components.append(off)
                    components.append(fmt)
                    pos = off + struct.Struct('@'+fmt).size
                    break
            else:
                raise ValueError('names do not match ordered attrs.')
        if kwargs.get('offset', False):
            offset = components[1]
            components[1] = ''
            return offset, struct.Struct(''.join(components))
        else:
            components[1] = '{}x'.format(components[1])
            return struct.Struct(''.join(components))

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

)M" << std::endl;

	//print<Dummy>();
	//print<Dummy2>();

	Struct<input_id>::py();
	Struct<uinput_setup>::py();
	Struct<input_absinfo>::py();
	Struct<uinput_abs_setup>::py();
	Struct<uinput_user_dev>::py();
	Struct<input_event>::py();

	uinput_setup tst{{0,1,2,3}, {'h', 'e', 'l', 'l', 'o', 0}, 4};

	std::cout << R"M(
CHAR_BIT = )M" << CHAR_BIT << R"M(
if __name__ == '__main__':
    cstr = )M"; printbytes(tst); std::cout << R"M(
    pystruct = uinput_setup(input_id(0, 1, 2, 3), b'hello', 4)
    assert len(cstr) == uinput_setup.size, 'sizes do not match.'
    cstruct = uinput_setup.decode(cstr)
    assert pystruct == cstruct, 'Parse from c does not match manual initialization.'
    assert pystruct.encode() == cstr, 'Encode from py does not match c str.'
    newproduct = pystruct(name=b'something else')
    assert newproduct.id == pystruct.id
    assert newproduct.name == b'something else'
    assert newproduct.ff_effects_max == pystruct.ff_effects_max

    offset, sub = pystruct.substruct('name', offset=True)
    assert sub.unpack_from(pystruct.encode(), offset)[0].split(b'\0', 1)[0] == b'hello'
    try:
        pystruct.substruct('ff_effects_max', 'name')
        assert False, "unordered names should fail"
    except ValueError:
        pass
    offset, sub = pystruct.substruct('name', 'ff_effects_max', offset=True)
    nm, fmax = sub.unpack_from(pystruct.encode(), offset)
    assert nm.split(b'\0',1)[0] == b'hello'
    assert fmax == 4

    assert (nm, fmax) == pystruct.substruct('name', 'ff_effects_max').unpack(pystruct.encode())

    print('pass')
)M" << std::endl;
	return 0;
}
