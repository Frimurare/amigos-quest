#!/usr/bin/env python3
"""Drive a real VICE (true drive emulation) through its binary monitor. Runs where x64sc is installed.
usage: vicemon.py disk.d64 script.py [-warp]      (the script gets the helpers below as globals)"""
import socket, struct, subprocess, sys, time, os, zlib

PORT = int(os.environ.get('VICEPORT', 6502))

class Vice:
    def __init__(self, disk, warp=True, extra=()):
        env = dict(os.environ, DISPLAY=os.environ.get('DISPLAY', ':99'))
        args = ['x64sc', '-controlport1device', '0' if os.environ.get('NOPORT1') else '37', '-controlport2device', '37', '-binarymonitor', '-binarymonitoraddress', f'ip4://127.0.0.1:{PORT}', '+sound'] \
               + (['-warp'] if warp else []) + (['-attach8ro'] if os.environ.get('RO') else []) + list(extra) + ['-autostart', disk]
        self.p = subprocess.Popen(args, env=env, stdout=open(f'/tmp/vice{PORT}.log', 'w'), stderr=subprocess.STDOUT)
        for _ in range(100):
            try: self.s = socket.create_connection(('127.0.0.1', PORT), timeout=30); break
            except OSError: time.sleep(.2)
        self.rid = 0
        if not os.environ.get('NOPORT1'): self.joy(0, 1)       # its device holds down the last three rows of the keyboard
        self.joy(0, 2)
        self.resume()

    def cmd(self, c, body=b''):
        self.rid += 1
        self.s.sendall(struct.pack('<BBIIB', 2, 2, len(body), self.rid, c) + body)
        while True:
            h = self._read(12)
            n = struct.unpack('<I', h[2:6])[0]; typ = h[6]; err = h[7]; rid = struct.unpack('<I', h[8:12])[0]
            data = self._read(n)
            if rid == self.rid:
                if err: raise RuntimeError(f'monitor error {err} for cmd {c:#x}')
                return data

    def _read(self, n):
        b = b''
        while len(b) < n:
            x = self.s.recv(n - len(b))
            if not x: raise EOFError
            b += x
        return b

    def resume(self): self.cmd(0xaa)
    # every command stops the machine; callers resume() afterwards
    def peek(self, a, n=1, bank=0):
        d = self.cmd(0x01, struct.pack('<BHHBH', 0, a, a + n - 1, 0, bank))[2:]
        self.np = getattr(self, 'np', 0) + 1
        if self.lives and self.np % 25 == 0:           # never more than five lives, neither in the memory nor on the screen
            h = self.cmd(0x01, struct.pack('<BHHBH', 0, 0x4800, 0x4806, 0, 0))[2:]; l = self.cmd(0x01, struct.pack('<BHHBH', 0, self.lives, self.lives, 0, 0))[2]
            if h[:5] == bytes((1, 13, 9, 7, 15)):
                self.seen = getattr(self, 'seen', 0) + 1
                if (l > 5 or not 27 <= h[6] <= 32) and (l, h[6]) != getattr(self, 'odd', 0): self.odd = (l, h[6]); print('MISS lives', l, 'on the screen', h[6] - 27, flush=True)
        self.resume(); return d
    lives = 0
    def totitle(self, L):                              # after GAME OVER: fire until the title is there, then fire once more
        e = time.time() + 60
        while time.time() < e and self.peek(0xd018)[0] & 0xfe == 0x20: self.joy(16); time.sleep(.2); self.joy(0); time.sleep(.3)      # until the loading picture
        while time.time() < e and self.peek(L['intitle'])[0] != 2:                       # the churchyard, perhaps with a name to write and save
            if self.peek(L['intitle'])[0] == 0 and self.peek(0xdd00)[0] & 3 == 2 and self.peek(0x5c00 + 22 * 40)[0] == 0x10: self.joy(16); time.sleep(.15); self.joy(0)
            time.sleep(.4)
        print('ok  ' if self.peek(L['intitle'])[0] == 2 else 'MISS', 'back to the title', flush=True); time.sleep(.6); self.joy(16); time.sleep(.3); self.joy(0)
    def poke(self, a, data, bank=0):
        self.cmd(0x02, struct.pack('<BHHBH', 0, a, a + len(data) - 1, 0, bank) + bytes(data)); self.resume()
    def pokes(self, *abs_):                            # several at once, the machine stands still until all are there
        for a, data in abs_: self.cmd(0x02, struct.pack('<BHHBH', 0, a, a + len(data) - 1, 0, 0) + bytes(data))
        self.resume()
    def joy(self, bits, port=2):
        self.cmd(0xa2, struct.pack('<HH', port - 1, 0xff ^ bits)); self.resume()      # pin levels (I/O simulation device)
    def keys(self, text):
        self.cmd(0x72, bytes([len(text)]) + text.encode()); self.resume()
    def screenshot(self, path):
        d = self.cmd(0x84, bytes((1, 0)))
        hlen = struct.unpack('<I', d[:4])[0]
        w, h, xo, yo, iw, ih, bpp = struct.unpack('<HHHHHHB', d[4:17])
        buf = d[-w * h:]
        pal = self.cmd(0x91, bytes((1,))); self.resume()
        cnt = struct.unpack('<H', pal[:2])[0]; i = 2; cols = []
        for _ in range(cnt):
            sz = pal[i]; cols.append(pal[i+1:i+4]); i += 1 + sz
        rows = []
        for y in range(h):
            line = buf[y*w:(y+1)*w]
            rows.append(b'\0' + b''.join(cols[v] if v < len(cols) else b'\0\0\0' for v in line))
        def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
        open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                               + chunk(b'IDAT', zlib.compress(b''.join(rows), 6)) + chunk(b'IEND', b''))

    def text(self, first=0):
        out = []
        d = self.peek(0x400, 1000)
        for r in range(first, 25):
            s = ''
            for c in d[r*40:r*40+40]:
                c &= 0x7f
                s += chr(64 + c) if 1 <= c <= 26 else chr(c) if 32 <= c < 64 else '.'
            out.append(s)
        return '\n'.join(out)

    def close(self):
        try: self.cmd(0xbb)
        except Exception: pass
        self.p.kill()

if __name__ == '__main__':
    v = Vice(sys.argv[1], warp='-warp' in sys.argv)
    try:
        import re; v.lives = int(re.search(r'^\s*lives\s*=\s*\$(\w+)', open('labels.txt').read(), re.M)[1], 16)
    except (OSError, TypeError): pass
    try:
        exec(open(sys.argv[2]).read(), {'v': v, 'time': time, 'sys': sys})
        print('lives looked at', getattr(v, 'seen', 0), 'times')
    finally:
        v.close()
