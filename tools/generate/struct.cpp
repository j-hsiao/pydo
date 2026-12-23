#include <iostream>
#include <cstddef>
#include <utility>
#include <stdexcept>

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

template<class Derived, class T, class...Member>
struct Nested {
	static constexpr std::size_t size = sizeof(T);
	static void print() { pprint(0, Member{}...); }

	static void py() {
		std::cout
			<< "class " << Derived::name << R"M((Struct):
    types = [)M"; namelist(Member{}...); std::cout << R"M(]
    nargs = [)M"; narglist(Member{}...); std::cout << R"M(]
    size = )M" << sizeof(T) << R"M(
    fmt = struct.Struct(')M"; print(); std::cout << R"M(')
    attrs = [)M" << Derived::sattrs << R"M(]
    def __init__(self, *args):
        """Initialize )M" << Derived::name << R"M(

        Arguments: )M" << Derived::attrs << R"M(
        """
        )M" << Derived::selfattrs << " = args\n"
			;
	}

	private:
		template<class V, class...Rem>
		static void narglist(V &&v, Rem&&...rem) {
			std::cout << V::nargs << ",";
			narglist(std::forward<Rem>(rem)...);
		}
		static void narglist() {}

		template<class V, class...Rem>
		static void namelist(V &&v, Rem&&...rem) {
			std::cout << V::name << ",";
			namelist(std::forward<Rem>(rem)...);
		}
		static void namelist() {}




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

};



#define MEMBER1(tp, mem) Member<decltype(tp::mem), offsetof(tp, mem)>
#define MEMBER2(tp, a, b) MEMBER1(tp, a), MEMBER1(tp, b)
#define MEMBER3(tp, a, ...) MEMBER1(tp, a), MEMBER2(tp, __VA_ARGS__)
#define MEMBER4(tp, a, ...) MEMBER1(tp, a), MEMBER3(tp, __VA_ARGS__)
#define MEMBER5(tp, a, ...) MEMBER1(tp, a), MEMBER4(tp, __VA_ARGS__)
#define MEMBER6(tp, a, ...) MEMBER1(tp, a), MEMBER5(tp, __VA_ARGS__)
#define MEMBER7(tp, a, ...) MEMBER1(tp, a), MEMBER6(tp, __VA_ARGS__)


#define OATTR1(self, a) #self "." #a
#define OATTR2(self, a, ...) OATTR1(self, a) ", " OATTR1(self, __VA_ARGS__)
#define OATTR3(self, a, ...) OATTR1(self, a) ", " OATTR2(self, __VA_ARGS__)
#define OATTR4(self, a, ...) OATTR1(self, a) ", " OATTR3(self, __VA_ARGS__)
#define OATTR5(self, a, ...) OATTR1(self, a) ", " OATTR4(self, __VA_ARGS__)
#define OATTR6(self, a, ...) OATTR1(self, a) ", " OATTR5(self, __VA_ARGS__)
#define OATTR7(self, a, ...) OATTR1(self, a) ", " OATTR6(self, __VA_ARGS__)

#define SATTR1(a)  "'" #a "'"
#define SATTR2(a, ...) SATTR1(a) ", " SATTR1(__VA_ARGS__)
#define SATTR3(a, ...) SATTR1(a) ", " SATTR2(__VA_ARGS__)
#define SATTR4(a, ...) SATTR1(a) ", " SATTR3(__VA_ARGS__)
#define SATTR5(a, ...) SATTR1(a) ", " SATTR4(__VA_ARGS__)
#define SATTR6(a, ...) SATTR1(a) ", " SATTR5(__VA_ARGS__)
#define SATTR7(a, ...) SATTR1(a) ", " SATTR6(__VA_ARGS__)

#define STR(...) #__VA_ARGS__

#define MKSTRUCT(tp, n, ...) \
	template<> struct Struct<tp>: public Nested<Struct<tp>, tp, MEMBER##n(tp, __VA_ARGS__)> { \
		static constexpr int nargs = n; \
		static constexpr const char * const name = #tp; \
		static constexpr const char * const attrs = #__VA_ARGS__; \
		static constexpr const char * const sattrs = SATTR##n(__VA_ARGS__); \
		static constexpr const char * const selfattrs = OATTR##n(self, __VA_ARGS__); \
	};

struct Dummy { int a; char b; int c; char d; };
struct Dummy2 { Dummy a; char x, y, z; };

MKSTRUCT(Dummy, 4, a, b, c, d)
MKSTRUCT(Dummy2, 4, a, x, y, z)
MKSTRUCT(input_id, 4, bustype, vendor, product, version)
MKSTRUCT(uinput_setup, 3, id, name, ff_effects_max)
MKSTRUCT(input_absinfo, 6, value, minimum, maximum, fuzz, flat, resolution)
MKSTRUCT(uinput_abs_setup, 2, code, absinfo)
MKSTRUCT(uinput_user_dev, 7, name, id, ff_effects_max, absmax, absmin, absfuzz, absflat)
MKSTRUCT(input_event, 5, input_event_sec, input_event_usec, type, code, value)


int main(int argc, char *argv[]) {
	std::cout << R"M(import struct
class Struct(object):
    def __iter__(self):
        for count, atr in zip(self.nargs, self.attrs):
            if count > 1:
                yield from getattr(self, atr)
            else:
                yield getattr(self, atr)
)M" << std::endl;

	//print<Dummy>();
	//print<Dummy2>();

	Struct<input_id>::py();
	Struct<uinput_setup>::py();
	Struct<input_absinfo>::py();
	Struct<uinput_abs_setup>::py();
	Struct<uinput_user_dev>::py();
	Struct<input_event>::py();

	return 0;
}
