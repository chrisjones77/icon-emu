#!/usr/bin/env python3
"""Install binaries into a new copy of a pinned icon-elks fileserver disk.
No mounting, root access or original-disk writes. Targets the fileserver console / Solo ICON; embedded workstation stays unchanged.
"""
import argparse, hashlib, pathlib, struct, subprocess, tempfile
p = argparse.ArgumentParser()
p.add_argument('source', type=pathlib.Path)
p.add_argument('output', type=pathlib.Path)
p.add_argument('--mfs', type=pathlib.Path, default=pathlib.Path.home()/'code/icon-elks/os/elks/elks/tools/bin/mfs')
a = p.parse_args()
root = pathlib.Path(__file__).resolve().parent.parent
expected = 'a16c4e16c0015008f290739fdb58349812d218d28f2242fcd09386f506b7e20f'
if hashlib.sha256(a.source.read_bytes()).hexdigest() != expected:
    p.error('Expected upstream v0.2.1 LEXICON disk; source checksum mismatch')
if a.output.exists(): p.error('Output already exists; choose a new path')
a.output.parent.mkdir(parents=True, exist_ok=True)
def mfs(disk, *args):
    subprocess.run([str(a.mfs), '-f', str(disk), *map(str,args)],check=True)
with tempfile.TemporaryDirectory(prefix='plant-elks-') as td:
    td = pathlib.Path(td)
    data = a.source.read_bytes()
    if data[64:68] != b'ICBI': p.error('Missing ICBI layout')
    base, count = struct.unpack_from('<II', data, 80)
    if not count or (base+count)*512 > len(data): p.error('Invalid C: bounds')
    fs = td/'root.img'; fs.write_bytes(data[base*512:(base+count)*512])
    # The release workstation floppy is 99% full. Keep it unchanged;
    # this build targets Solo ICON / the fileserver console.
    for name in ('plant', 'plant-test', 'plant-sound-test'):
        mfs(fs,'cp',root/'build/elks'/name,'/root/'+name)
    checker = a.mfs.with_name('mfsck')
    subprocess.run([str(checker), '-f', str(fs)], check=True)
    out = bytearray(data); out[base*512:(base+count)*512] = fs.read_bytes()
    with a.output.open('xb') as f: f.write(out)
print(hashlib.sha256(a.output.read_bytes()).hexdigest(), a.output)
