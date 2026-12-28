"""Independent FAT12 walk, fixtures, fingerprints and optional p10/p11 compiler check."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import struct
import subprocess
import tempfile
from build import ROOT, check, payload, sha, floppy, checked


def read12(data):
    check(len(data) == 1474560 and data[510:512] == b'\x55\xaa', 'IMG signature')
    bps, spc, reserved, count, roots, total, media, sectors, track, heads = struct.unpack_from(
        '<HBHBHHBHHH', data, 11)
    check((bps, spc, reserved, count, roots, total, media, sectors, track, heads) ==
          (512, 1, 1, 2, 224, 2880, 240, 9, 18, 2), 'FAT12 geometry')
    fat = data[512:5120]
    check(fat[:3] == b'\xf0\xff\xff' and fat == data[5120:9728], 'FAT copies')
    root = (reserved + sectors*count)*bps
    start = root + roots*32
    files = {}
    used = set()
    for pos in range(root, start, 32):
        if data[pos] == 0:
            break
        if data[pos+11] == 8:
            continue
        name = data[pos:pos+8].decode().strip() + '.' + data[pos+8:pos+11].decode().strip()
        c, size = struct.unpack_from('<HI', data, pos+26)
        buf = bytearray()
        while c < 4088:
            check(2 <= c <= 2848 and c not in used, 'Bad/shared cluster')
            used.add(c)
            offset = start + (c-2)*bps
            buf += data[offset:offset+bps]
            bit = c*12
            val = int.from_bytes(fat[bit//8:bit//8+2], 'little')
            c = (val >> (bit%8)) & 0xfff
        check(name not in files and len(buf)-bps < size <= len(buf), 'Directory/chain mismatch')
        files[name] = bytes(buf[:size])
    return files


def variants(wat):
    wat = wat.resolve()
    tests = ROOT / 'tests'
    src = (tests / 'W31TEST.C').read_bytes()
    check(src.count(b'pump(14000);') == 1, 'p11 source')
    pins = json.loads((tests / 'variants.json').read_text())
    env = dict(os.environ, WATCOM=str(wat), INCLUDE=str(wat/'h')+';'+str(wat/'h/win'),
               PATH=str(wat/'binnt64')+os.pathsep+os.environ['PATH'])
    for node in 'AB':
        versions = {}
        for label, source in [('p10', src.replace(b'pump(14000);', b'pump(3200);')), ('p11', src)]:
            with tempfile.TemporaryDirectory() as td:
                path = Path(td)
                (path/'W31TEST.C').write_bytes(source)
                (path/'NODE.H').write_bytes((tests/('NODE'+node+'.H')).read_bytes())
                subprocess.run([str(wat/'binnt64/wcl.exe'), '-bt=windows', '-ml', '-2', '-w4', '-we',
                                '-fe=W31TEST.EXE', 'W31TEST.C', '-l=windows'],
                               cwd=td, env=env, check=True, timeout=60)
                data = (path/'W31TEST.EXE').read_bytes()
                checked(data, pins[node][label], label)
                ne = struct.unpack_from('<I', data, 60)[0]
                seg = ne + struct.unpack_from('<H', data, ne+34)[0]
                shift = struct.unpack_from('<H', data, ne+50)[0]
                check(data[ne:ne+2] == b'NE' and struct.unpack_from('<H', data, seg)[0] << shift == 260,
                      'Unexpected segment base')
                versions[label] = data
        old, new = versions.values()
        check(len(old) == len(new) == 6896 and [i for i in range(6896) if old[i] != new[i]] ==
              [0xa40, 0xa41], 'Unexpected p10/p11 diff')
        print(node, 'p10 -> p11', old[0xa3f:0xa47].hex(), new[0xa3f:0xa47].hex())


def verify(folder):
    results = json.loads((ROOT/'docs/results.json').read_text())
    pins = json.loads((ROOT/'docs/floppies.json').read_text())
    for node in 'AB':
        peer = 'B' if node == 'A' else 'A'
        data = (folder/('W31KIT-'+node+'.img')).read_bytes()
        files = read12(data)
        expected = payload(node, files)
        check(files == expected and data == floppy(expected, node), 'Non-reproducible content')
        checked(data, pins[node], 'floppy '+node)
        for case in ('031','033','034','035'):
            paper = results[case]['prints'][peer]
            check(sha(files['LETTER.TXT']) == paper['source'] and paper['raw'] == paper['expected_raw']
                  and paper['text'] == paper['expected_text'] and all(paper['checks'].values()), case)
        save = results['034']['save'][peer]
        check(sha(files['LETTER.TXT']) == save['observed'] == save['expected'], 'Save As')
        tr = results['035']['transfer'][node]
        check(tr['write'] == tr['write_covered'] == len(files[node+'DATA.BIN']), 'write coverage')
        check(tr['read'] == tr['read_covered'] == results['035']['transfer'][peer]['write'], 'read coverage')
        print(node, len(files), 'files verified', sha(data))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('--watcom', type=Path)
    args = p.parse_args()
    verify(args.folder)
    if args.watcom:
        variants(args.watcom)
