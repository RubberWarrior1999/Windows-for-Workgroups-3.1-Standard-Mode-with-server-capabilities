"""Build two data floppies or a private DOS disk. Python 3.10+, standard library."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import struct
import subprocess
import tempfile

import fat16

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
PINS = json.loads((ROOT / 'components.json').read_text('utf-8'))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(data, digest, name):
    check(sha(data) == digest, 'SHA-256 mismatch: ' + name)
    return data


def build_tools(watcom):
    watcom = watcom.resolve()
    exe = watcom / 'binnt64/wcl.exe'
    env = dict(os.environ, WATCOM=str(watcom),
               PATH=str(exe.parent) + os.pathsep + os.environ['PATH'])
    programs = {}
    with tempfile.TemporaryDirectory() as temp:
        cwd = Path(temp)
        for name, target, model in [('SHARECHK', 'dos', '-ms'), ('WGSTART', 'windows', '-ml')]:
            source = name + '.C'
            output = name + '.EXE'
            (cwd / source).write_bytes((SRC / source).read_bytes())
            env['INCLUDE'] = str(watcom / 'h')
            args = [str(exe), '-bt=' + target, model, '-2', '-w4', '-we',
                    '-fe=' + output, source, '-l=' + target]
            if target == 'windows':
                env['INCLUDE'] += ';' + str(watcom / 'h/win')
                args.append(str(watcom / 'lib286/win/ddeml.lib'))
            subprocess.run(args, cwd=cwd, env=env, check=True, timeout=60)
            programs[output] = (cwd / output).read_bytes()
    return programs


def programs_from(folder):
    return {Path(k).name: (folder / Path(k).name).read_bytes() for k in PINS['tools']}


def payload(node, programs):
    check(node in ('A', 'B'), 'Select A or B')
    peer = 'B' if node == 'A' else 'A'
    files = {}
    for key, pin in PINS['tools'].items():
        name = Path(key).name
        files[name] = checked(programs[name], pin, name)
    for name in ['GO286.BAT', 'INSTALL.BAT', 'README.TXT', 'WINBOOT.INI',
                 'WIN.INI', 'PROGMAN.INI', 'CONFIG.SYS', 'PROTOCOL.INI']:
        text = (SRC / name).read_text('ascii').replace('@ME@', node).replace('@PEER@', peer)
        files['CONFIG.TXT' if name == 'CONFIG.SYS' else name] = text.replace('\n', '\r\n').encode('ascii')
    length, seed = (8197, 21) if node == 'A' else (12291, 99)
    files[node + 'DATA.BIN'] = bytes((i*53+i//13+seed) % 256 for i in range(length))
    files['LETTER.TXT'] = ('Windows for Workgroups 3.1\r\nWFW31_DESKTOP_' + node +
                           '\r\nRemote document from ' + node + ' on 80286\r\n').encode('ascii')
    return files


def floppy(files, node):
    disk = bytearray(2880 * 512)
    disk[:11] = b'\xeb\x3c\x90WG286   '
    struct.pack_into('<HBHBHHBHHHII', disk, 11, 512, 1, 1, 2, 224, 2880, 240, 9, 18, 2, 0, 0)
    label = ('WFW31-' + node).ljust(11).encode()
    struct.pack_into('<BBBI11s8s', disk, 36, 0, 0, 41, 0x28631000 + ord(node), label, b'FAT12   ')
    disk[62:66] = b'\xcd\x18\xeb\xfc'  # BIOS fallback. No DOS bootstrap.
    disk[510:512] = b'\x55\xaa'
    table = bytearray(4608)
    table[:3] = b'\xf0\xff\xff'
    root = 19 * 512
    disk[root:root+12] = label + b'\x08'
    cluster = 2
    check(len(files) < 224, 'Root directory full')
    for i, (name, data) in enumerate(sorted(files.items()), 1):
        count = (len(data)+511)//512
        check(count and cluster+count <= 2849, 'Invalid floppy file size')
        entry = root + i * 32
        disk[entry:entry+12] = fat16.short(name) + b'\x20'
        struct.pack_into('<HHI', disk, entry+24, 0x219c, cluster, len(data))
        offset = (33 + cluster - 2) * 512
        disk[offset:offset+len(data)] = data
        for j in range(count):
            val = 4095 if j == count-1 else cluster+1
            pos = cluster * 3 // 2
            word = int.from_bytes(table[pos:pos+2], 'little')
            word = ((word & 15) | val << 4) if cluster % 2 else ((word & 61440) | val)
            struct.pack_into('<H', table, pos, word)
            cluster += 1
    disk[512:5120] = disk[5120:9728] = table
    return bytes(disk)


def private_disk(node, kit, template, original, base):
    """The caller supplies original expanded Windows files and a fresh DOS/network installation."""
    check(__debug__, 'Do not use -O with fat16.py')
    check(len(template) == 33546240 and template[510:512] == b'\x55\xaa', 'DOS template geometry')
    vbr = 63*512
    check(template[vbr+510:vbr+512] == b'\x55\xaa', 'VBR signature')
    files = {k: checked(base[k], v, k) for k, v in PINS['dos_net'].items()}
    for k, v in PINS['wfw31'].items():
        if k == 'WINDOWS/WIN.COM':
            data = b''.join(checked(original[n], PINS['loader'][n], n)
                            for n in ('WIN.CNF', 'VGALOGO.LGO', 'VGALOGO.RLE'))
        else:
            data = original[Path(k).name]
        files[k] = checked(data, v, k)
    ini = base['NET/SYSTEM.INI']
    settings = [s.strip().upper() for s in ini.splitlines()]
    for s in ['COMPUTERNAME=R7'+node, 'FILESHARING=YES', 'PRINTSHARING=YES',
              'PREFERREDREDIR=FULL', 'WORKGROUP=WORKGROUP', 'AUTOLOGON=NO']:
        check(settings.count(s.encode()) == 1, 'Check NET/SYSTEM.INI: ' + s)
    check(b'[PASSWORD LISTS]' not in settings and b'.PWL' not in ini.upper(), 'Use fresh network setup')
    check(base['NET/WFWSYS.CFG'], 'Missing local server database')
    files.update({'NET/SYSTEM.INI': ini, 'NET/WFWSYS.CFG': base['NET/WFWSYS.CFG'],
                  'AUTOEXEC.BAT': b'@ECHO OFF\r\nECHO Isolated test network only. Run C:\\GO286.BAT manually.\r\n',
                  'TEMP/EMPTY.TXT': b'\r\n'})
    for dest, name in [('CONFIG.SYS','CONFIG.TXT'), ('NET/PROTOCOL.INI','PROTOCOL.INI'),
                       ('WINDOWS/SYSTEM.INI','WINBOOT.INI'), ('WINDOWS/WIN.INI','WIN.INI'),
                       ('WINDOWS/PROGMAN.INI','PROGMAN.INI'), ('WINDOWS/WGSTART.EXE','WGSTART.EXE'),
                       ('GO286.BAT','GO286.BAT'), ('SHARECHK.EXE','SHARECHK.EXE'),
                       ('LAB/LETTER.TXT','LETTER.TXT'), ('LAB/'+node+'DATA.BIN',node+'DATA.BIN')]:
        files[dest] = kit[name]
    entries = dict(files)
    entries['!000.SYS'] = entries.pop('IO.SYS')
    entries['!001.SYS'] = entries.pop('MSDOS.SYS')
    disk = bytearray(fat16.build(entries, template[:512])[0])
    check(disk[:512] == template[:512] and disk[vbr+11:vbr+36] == template[vbr+11:vbr+36],
          'MBR or FAT16 geometry mismatch')
    check(not any(template[462:510]), 'Use single partition template')
    disk[vbr:vbr+512] = template[vbr:vbr+512]
    root = 192*512
    for i, name in enumerate(('IO.SYS', 'MSDOS.SYS')):
        off = root + i*32
        check(disk[off:off+11] == fat16.short('!00%d.SYS' % i), 'Unexpected root order')
        disk[off:off+12] = fat16.short(name) + b'\x07'
    check(disk[root+26:root+28] == b'\x02\x00', 'IO.SYS must start at cluster 2')
    check(fat16.read(bytes(disk)) == files, 'FAT16 round trip')
    return bytes(disk)


def write_new(path, data):
    with path.open('xb') as f:
        f.write(data)
    checked(path.read_bytes(), sha(data), str(path))
    print(sha(data), path.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, help='New directory outside this checkout')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--watcom', type=Path)
    source.add_argument('--tools', type=Path, help='Two verified EXEs from either data floppy')
    parser.add_argument('--node', choices=['A', 'B'])
    parser.add_argument('--template', type=Path)
    parser.add_argument('--windows', type=Path)
    parser.add_argument('--dos', type=Path)
    a = parser.parse_args()
    hdd = [a.node, a.template, a.windows, a.dos]
    check(not any(hdd) or all(hdd), 'Supply all four private build parameters')
    check(not a.out.resolve().is_relative_to(ROOT), 'Keep outputs outside checkout')
    programs = build_tools(a.watcom) if a.watcom else programs_from(a.tools)
    if a.node:
        needed = {Path(k).name for k in PINS['wfw31'] if k != 'WINDOWS/WIN.COM'} | set(PINS['loader'])
        originals = {k: (a.windows / k).read_bytes() for k in needed}
        base = {k: (a.dos / k).read_bytes() for k in [*PINS['dos_net'], 'NET/SYSTEM.INI', 'NET/WFWSYS.CFG']}
        data = private_disk(a.node, payload(a.node, programs), a.template.read_bytes(), originals, base)
        a.out.mkdir()
        write_new(a.out / ('PRIVATE-'+a.node+'.img'), data)
    else:
        a.out.mkdir()
        for node in 'AB':
            write_new(a.out / ('W31KIT-'+node+'.img'), floppy(payload(node, programs), node))


if __name__ == '__main__':
    main()
