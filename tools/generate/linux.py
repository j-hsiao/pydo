"""Generate python modules with #define constants."""
import subprocess as sp
import io
import os
import re
import sys
import textwrap


# search for #define ... lines
constant = re.compile(r'^\s*#\s*define\s+(?P<name>\w+)\s+(?P<value>[^/\s]\S*)')
# search for struct name {... lines
struct = re.compile(r'^\s*struct\s+(?P<name>\w+)\s+')

def generate(*targets):
    with io.StringIO() as f:
        orig = sys.stdout
        sys.stdout = f
        try:
            print('#include <iostream>')
            for t in targets:
                print('#include <{}>'.format(t))
            print('int main(int argc, char *argv[]) {')
            includes = [extract_codes(t) for t in targets]
            if all(includes):
                print(textwrap.dedent(
                    '''
                      return 0;
                    }'''))
                return f.getvalue(), set(includes)
        finally:
            sys.stdout = orig
    return None, None


class CStructParser(object):
    parse = (
        (b'struct', [b';', (), None]),
        (b'{', [b'}', (), None]),
        (b'"', [b'"', [b'\\"'], ()]),
        (b"'", [b"'", [], ()]),
        (b'//', [b'\n', [], ()]),
        (b'/*', [b'*/', [], ()]),
    )
    parse[0][1][2] = parse[1][1][2] = [_[0] for _ in parse]

    def __init__(self):
        self.members = []

    def __call__(self, line):
        line = line.lstrip().encode()
        view = memoryview(line)
        i = 0
        while i < len(view):
            tgt, ignore, allowed = self.stack[-1]
            for item in ignore:
                if view[i:i+len(item)] == item:
                    i += len(item)
                    break
            else:









def extract_codes(path):
    includes = []
    for k, v in os.environ.items():
        if v and (k.endswith('INCLUDE_PATH') or k == 'CPATH' or 'INCLUDE' in k):
            includes.extend(v.split(os.pathsep))
    includes.extend(['/usr/include', '/usr/local/include'])
    structs = []
    stack = []
    for includedir in includes:
        try:
            f = open(os.path.join(includedir, path), 'r')
        except Exception:
            continue
        with f:
            print('  //', path)
            for line in f:
                if struct.match(line):
                    line = line.split('struct', 1)[-1]
                    name, line = line.lstrip().split(None, 1)
                    structs.append({'name': name})
                    stack.append(';')
                if stack:
                    while line:
                        line = line.lstrip()

                        for start, stop, ignore in ('{}', '""', "''", )

                        if line.startswith('{'):
                            stack.append('}')
                            line = line[1:]
                        elif line.startswith('"'):
                            stack.append('"')
                            line = line[1:]



                    continue
                mtch = constant.match(line)
                if mtch:
                    name = mtch.group('name')
                    value = mtch.group('value')
                    if name.isupper() and value and not value.startswith("'"):
                        print(
                            '  std::cout << "{name} = " << {name} << std::endl;'.format(
                            name=mtch.group('name')))
                    else:
                        print('ignore', name, value, '...', file=sys.stderr)
                    continue

            return includedir


    raise ValueError('Bad header {}'.format(path))

def topy(name, code, includes):
    name = os.path.splitext(name)[0]
    dn = os.path.dirname(name)
    bn = os.path.basename(name)
    if dn:
        if not os.path.isdir(dn):
            try:
                os.makedirs(dn)
            except Exception:
                dn = '.'
    else:
        dn = '.'
    cpp = os.path.join(dn, bn.join(['.', '.cpp']))
    exe = os.path.join(dn, '.'+bn)
    with open(cpp, 'w') as f:
        f.write(code)
    cmd = ['g++', '-std=c++11', '-o', exe, cpp]
    for d in set(includes):
        cmd.append('-I')
        cmd.append(d)
    sp.check_call(cmd)
    stdo = sp.check_output([exe])
    py = os.path.join(dn, bn.replace('-', '_') + '.py')
    with open(py, 'wb') as f:
        f.write(stdo)

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument(
        'outdir', help='output directory', nargs='?',
        default=os.path.join(os.path.dirname(__file__), '..', 'src', 'jhsiao', 'pydo', 'km'),
    )
    args = p.parse_args()
    for header in (
        'linux/input.h',
        'linux/input-event-codes.h',
        'linux/uinput.h'
    ):
        code, includes = generate(header)
        if code:
            topy(os.path.join(args.outdir, header), code, includes)
