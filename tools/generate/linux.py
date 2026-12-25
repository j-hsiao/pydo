"""Generate python modules with #define constants."""
import subprocess as sp
import io
import os
import re
import sys
import textwrap


# search for #define ... lines
constant = re.compile(r'^\s*#\s*define\s+(?P<name>\w+)\s+(?P<value>[^/\s]\S*)')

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


def extract_codes(path):
    includes = []
    for k, v in os.environ.items():
        if v and (k.endswith('INCLUDE_PATH') or k == 'CPATH' or 'INCLUDE' in k):
            includes.extend(v.split(os.pathsep))
    includes.extend(['/usr/include', '/usr/local/include'])
    for includedir in includes:
        try:
            f = open(os.path.join(includedir, path), 'r')
        except Exception:
            continue
        with f:
            print('  //', path)
            for line in f:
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
    build = os.path.join(os.path.dirname(__file__), '.build')
    name = os.path.splitext(name)[0]
    dn = os.path.dirname(name)
    bn = os.path.basename(name)
    if not os.path.isdir(build):
        try:
            os.makedirs(build)
        except Exception:
            pass
    if dn:
        if not os.path.isdir(dn):
            try:
                os.makedirs(dn)
            except Exception:
                dn = '.'
    else:
        dn = '.'
    cpp = os.path.join(build, bn+'.cpp')
    exe = os.path.join(build, bn)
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
        default=os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'jhsiao', 'pydo', 'km'),
    )
    args = p.parse_args()
    allincludes = set()
    for header in (
        'linux/input.h',
        'linux/input-event-codes.h',
        'linux/uinput.h'
    ):
        code, includes = generate(header)
        if code:
            headout = os.path.join(
                args.outdir, '_linux', 'generated', os.path.basename(header))
            topy(headout, code, includes)
            allincludes.update(includes)

    exe = os.path.join(os.path.dirname(__file__), '.build', 'structs')
    cpp = os.path.join(os.path.dirname(__file__), 'structs.cpp')
    cmd = ['g++', '-std=c++11', '-o', exe, cpp]
    for item in allincludes:
        cmd.append('-I')
        cmd.append(item)
    sp.check_call(cmd)
    stdo = sp.check_output([exe])
    with open(os.path.join(args.outdir, '_linux', 'generated', 'structs.py'), 'wb') as f:
        f.write(stdo)

