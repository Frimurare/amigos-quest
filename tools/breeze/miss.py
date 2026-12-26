import sys; sys.argv=['x','/dev/null']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('make.py').read())
import librosa
y,sr=librosa.load('tonal.wav',sr=22050)
H=256; C=np.abs(librosa.cqt(y,sr=sr,hop_length=H,fmin=librosa.midi_to_hz(48),n_bins=60)); 
gt=[]                                   # start of each half pulse in the recording
for i in range(BARS*3): gt+=[G[i+1],G[i+1]+(G[i+2]-G[i+1])*2/3]
gt=np.array(gt)
def rise(i):                            # which pitches get louder here (attack), midi->strength
    a=int(gt[i]*sr/H); pre=C[:,max(0,a-9):max(1,a-3)].mean(1); post=C[:,a+3:a+12].mean(1); return post-pre,post
ref=np.percentile(C,99)
why={'ok':0}; rows=[]
for i in range(BARS*6):
    d,p=rise(i); c=[(s,e,m,v) for s,e,m,v in t if hs(s)==i]
    top=int(np.argmax(d[12:41]))+60; att=d[top-48]/ref
    rows.append((i,lead[i],top,att,c))
print('half pulses with a clear attack in the recording but no note from us:')
k=0; tot=0
from collections import Counter
W=Counter()
for i,l,top,att,c in rows:
    if att>.25: tot+=1
    if att>.25 and l in(0,255):
        k+=1; cc=[(nm(m),v,round(e-s,2)) for s,e,m,v in c if m>=55]
        w="nothing found by basic-pitch" if not cc else 'filtered'; W[w,'off' if i%2 else 'on']+=1
        if k<40: print(i//6,i%6,'attack',nm(top),round(float(att),2),cc[:5])
print(k,'of',tot,W)
print('our note is not the one that attacks:',sum(1 for i,l,top,att,c in rows if att>.25 and 0<l<255 and (l-top)%12),'octave wrong',sum(1 for i,l,top,att,c in rows if att>.25 and 0<l<255 and (l-top)%12==0 and l!=top),'same',sum(1 for i,l,top,att,c in rows if att>.25 and l==top))
