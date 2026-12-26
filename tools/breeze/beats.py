"""the pulses of the recording one by one (it slows down after 66 s) -> pulses.npy"""
from q import *
import librosa
y,sr=librosa.load('pix.mp3',sr=22050); o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=128)
_,bt=librosa.beat.beat_track(onset_envelope=o,sr=sr,hop_length=128,start_bpm=157,tightness=300,units='time',trim=False)
# pull every pulse to the note onsets around it, smoothly
on=np.array([(s,v*(e-s)**.3) for s,e,m,v in t+b if v>45]); g=bt.astype(float)
for _ in range(4):
    d=np.zeros(len(g)); w=np.zeros(len(g))
    for i,x in enumerate(g):
        k=abs(on[:,0]-x)<.085
        if k.any(): d[i]=np.average(on[k,0]-x,weights=on[k,1]); w[i]=on[k,1].sum()
    ker=np.exp(-.5*(np.arange(-4,5)/1.8)**2); g=g+np.convolve(d*w,ker,'same')/(np.convolve(w,ker,'same')+20)
i=int(np.argmin(abs(g-82.63))); g=np.concatenate([g[:i],82.63+np.array([0,.46,.93,1.42,1.92,2.43,2.95])])      # the last pulses, where the drums are gone: read off the notes
np.save('pulses.npy',g); print(len(g),'pulses, first',g[:3].round(2),'last',g[-3:].round(2),'gaps',np.diff(g).min().round(3),np.diff(g).max().round(3))
if __name__=='__main__':
    def fr(s): i=int(np.searchsorted(g,s))-1; return (i,(s-g[i])/(g[i+1]-g[i])) if 0<=i<len(g)-1 else None
    for f,r in(('bass',b),('tonal',t)):
        for lo,hi in((0,66),(66,85)):
            h=np.zeros(12)
            for s,e,m,v in r:
                p=fr(s)
                if p and lo<=s<hi: h[int(p[1]*12+.5)%12]+=v
            print(f,lo,hi,'position in the pulse /12',(h/h.sum()).round(2))
    # the bar line, section by section: weight of long low notes on each pulse mod 3
    n=len(g); B=np.zeros(n); C=np.zeros(n)
    S=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=512); ch=np.array([S[:,int(g[i]*sr/512):int(g[i+1]*sr/512)+1].mean(1) for i in range(n-1)]); ch/=np.linalg.norm(ch,axis=1,keepdims=True)
    for i in range(1,n-1): C[i]=1-ch[i]@ch[i-1]
    for s,e,m,v in b:
        p=fr(s)
        if p and (p[1]<.2 or p[1]>.85): B[p[0]+(p[1]>.85)]+=v*(e-s)
    for a in range(0,n,24): print(a,'bass',[int(B[a:a+24][(np.arange(a,min(a+24,n))%3)==q].sum()) for q in range(3)],'chord change',[round(float(C[a:a+24][(np.arange(a,min(a+24,n))%3)==q].mean()),2) for q in range(3)])
