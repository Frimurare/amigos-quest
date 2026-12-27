#!/usr/bin/env python3
"""recording of tools/record.py -> mp4 with sound. usage: clip.py recdir out.mp4 [first frame] [last frame]"""
import json, struct, subprocess, sys, wave, zlib
rec, out = sys.argv[1:3]; R = json.load(open(f'{rec}/rec.json')); w, h, fps = R['w'], R['h'], R['fps']
a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else R['frames']
raw = open(f'{rec}/sound.wav', 'rb').read(); ch, rate = struct.unpack('<HI', raw[22:28]); pcm = raw[44:]; secs = len(pcm) / (2 * ch * rate)
with wave.open(f'{rec}/fixed.wav', 'wb') as o: o.setnchannels(ch); o.setsampwidth(2); o.setframerate(rate); o.writeframes(pcm)
print('video %.2f s, sound %.2f s' % (R['frames'] / fps, secs)); assert abs(R['frames'] / fps - secs) < .3
planes = [bytes((R['pal'][i][c] if i < len(R['pal']) else 0) for i in range(256)) for c in (1, 2, 0)]
data = zlib.decompress(open(f'{rec}/frames.z', 'rb').read()); T = (b - a) / fps
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'gbrp', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-ss', str(a / fps), '-t', str(T), '-i', f'{rec}/fixed.wav',
    '-vf', 'crop=352:232:120:40,scale=1408:928:flags=neighbor,scale=1318:928:flags=bicubic,setsar=1', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-af', f'afade=t=in:d=0.05,volume=2.4,afade=t=out:st={T - .4:.3f}:d=0.4', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for f in range(a, b):
    d = data[f*w*h:(f+1)*w*h]
    for t in planes: p.stdin.write(d.translate(t))
p.stdin.close(); assert p.wait() == 0; print(out, '%.1f s' % T)
