#!/usr/bin/env python3
"""Write a 35 track .d64.  usage: mkd64.py out.d64 "disk name" name=file[@loadaddr] ...
@loadaddr prepends a PRG load address (hex) to a raw file."""
import sys
SPT = [21]*17 + [19]*7 + [18]*6 + [17]*5
INTERLEAVE = int(__import__('os').environ.get('INTERLEAVE', 10))
ofs = lambda t, s: (sum(SPT[:t-1]) + s) * 256

def pet(s, n):
    return bytes(s.upper().encode('ascii'))[:n].ljust(n, b'\xa0')

def main(out, label, files):
    img = bytearray(sum(SPT) * 256)
    free = {t: set(range(SPT[t-1])) for t in range(1, 36)}
    free[18] -= {0, 1}
    order = [t for d in range(1, 18) for t in (18 - d, 18 + d) if 1 <= t <= 35]
    entries = []
    for name, data in files:
        chain = []; last = 0
        for i in range((len(data) + 253) // 254):
            t = next(t for t in order if free[t])
            s = last if not chain or chain[-1][0] != t else (chain[-1][1] + INTERLEAVE) % SPT[t-1]
            while s not in free[t]: s = (s + 1) % SPT[t-1]
            free[t].remove(s); chain.append((t, s))
        for i, (t, s) in enumerate(chain):
            part = data[i*254:(i+1)*254]
            sec = bytearray(256)
            sec[0:2] = bytes(chain[i+1]) if i + 1 < len(chain) else bytes((0, len(part) + 1))
            sec[2:2+len(part)] = part
            img[ofs(t, s):ofs(t, s)+256] = sec
        entries.append((name, chain[0], len(chain)))
    assert len(entries) <= 32
    dirsec = [1, 4, 7, 10][:(len(entries) + 7) // 8]
    for k, sector in enumerate(dirsec):
        free[18].discard(sector)
        d = bytearray(256); d[0:2] = bytes((18, dirsec[k+1])) if k + 1 < len(dirsec) else b'\x00\xff'
        for i, (name, (t, s), n) in enumerate(entries[k*8:k*8+8]):
            e = i * 32
            d[e+2] = 0x82; d[e+3] = t; d[e+4] = s; d[e+5:e+21] = pet(name, 16); d[e+30] = n & 255; d[e+31] = n >> 8
        img[ofs(18, sector):ofs(18, sector)+256] = d
    bam = bytearray(256); bam[0:3] = bytes((18, 1, 0x41))
    for t in range(1, 36):
        bits = sum(1 << s for s in free[t])
        bam[4*t:4*t+4] = bytes((len(free[t]), bits & 255, bits >> 8 & 255, bits >> 16 & 255))
    bam[0x90:0xa0] = pet(label, 16)
    bam[0xa0:0xab] = b'\xa0\xa0CR\xa02A\xa0\xa0\xa0\xa0'
    img[ofs(18, 0):ofs(18, 0)+256] = bam
    open(out, 'wb').write(img)
    print(out, ', '.join(f'{n} {c} blocks' for n, _, c in entries),
          f'- {sum(len(v) for t, v in free.items() if t != 18)} blocks free')

if __name__ == '__main__':
    out, label, *specs = sys.argv[1:]
    files = []
    for sp in specs:
        name, path = sp.split('=', 1)
        addr = None
        if '@' in path: path, addr = path.rsplit('@', 1)
        data = open(path, 'rb').read()
        if addr: data = int(addr, 16).to_bytes(2, 'little') + data
        files.append((name, data))
    main(out, label, files)
