"""does the waltz on the moon play the right notes? usage: pitchw.py film.mp4 first-second last-second"""
import sys,subprocess,numpy as np
sys.path.insert(0,'tools'); import waltz
raw=subprocess.run(['ffmpeg','-loglevel','error','-ss',sys.argv[2],'-to',sys.argv[3],'-i',sys.argv[1],'-ac','1','-ar','22050','-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(raw,'<i2').astype(float); sr=22050; fps=985248/(63*312); st=8/fps
L=waltz.lead; N=[(L[i]+24 if L[i]<200 else None,L[i+1]) for i in range(0,len(L),2)]
def en(t,m,d):
    a=x[int(t*sr):int((t+d)*sr)]; a=a*np.hanning(len(a)); f=440*2**((m-69)/12); n=np.arange(len(a)); return abs(np.dot(a,np.exp(-2j*np.pi*f*n/sr)))/len(a)
best=(0,0)
for off in np.arange(-1,2,.02):
    t=off;s=0;k=0
    for m,d in N:
        if m and t>0 and t+.3<len(x)/sr: s+=en(t+.02,m,.25);k+=1
        t+=d*st
    if s/k>best[0]: best=(s/k,off)
t=best[1]; o='';bad=k=0
for m,d in N:
    if m and t>0 and t+.3<len(x)/sr:
        e={q:en(t+.02,m+q,min(d*st,.3)) for q in range(-2,3)}; b=max(e,key=e.get); k+=1; bad+=b!=0; o+='%d%s '%(m,'' if b==0 else '(%+d)'%b)
    t+=d*st
print('offset %.2f'%best[1],k,'notes',bad,'off'); print(o)
