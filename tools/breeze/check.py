from q import *
import librosa,sys
y,sr=librosa.load(sys.argv[1] if len(sys.argv)>1 else 'sid.wav',sr=22050); o,_=librosa.load('tonal.wav',sr=22050); bb,_=librosa.load(D+'bass.wav',sr=22050); o=o+bb
i=np.where(abs(y)>.02)[0][0]/sr; print('starts',round(i,2),'len',round(len(y)/sr,1),'peak',abs(y).max().round(2))
h=512; F=985248/(63*312)
import re; m=re.search(r'p_dur(.*?)p_lead',open('/home/ulf/c64dev/amigo/src/breeze.inc').read(),re.S)[1]; du=[int(x) for x in re.findall(r'\d+',m)]
TB=np.concatenate([[0],np.cumsum(du)])[::2]/F; TA=np.load('pulses.npy')[1:]; n=min(len(TB),len(TA))-3       # the pulses in the C64 and in the recording
CO=librosa.feature.chroma_cqt(y=o,sr=sr,hop_length=h); CS=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=h)
def st(C,t0,p): 
    A=np.array([C[:,int((t0+p[k])*sr/h):int((t0+p[k+1])*sr/h)+1].mean(1) for k in range(n)]); A-=A.mean(1,keepdims=True); return A/(np.linalg.norm(A,axis=1,keepdims=True)+1e-9)
A=st(CO,0,TA); best=max((float((A*st(CS,i+d,TB)).sum(1).mean()),d) for d in np.arange(0,.4,.02)); B=st(CS,i+best[1],TB); c=(A*B).sum(1)
print('match',best,'pulses',n,'per 8 bars',[round(float(c[k:k+24].mean()),2) for k in range(0,n,24)]); r=np.random.default_rng(1); print('shuffled',(A*B[r.permutation(n)]).sum(1).mean().round(3))
# the same note onsets? distance from every strong onset in the recording to the nearest one here
oo=librosa.onset.onset_detect(y=o,sr=sr,hop_length=128,units='time'); os_=librosa.onset.onset_detect(y=y,sr=sr,hop_length=128,units='time')-i-best[1]+TA[0]
for a in range(0,84,12):
    w=[os_[np.argmin(abs(os_-x))]-x for x in oo if a<=x<a+12]; print('from',a,'s: onsets within 40 ms',f'{np.mean(np.abs(w)<.04):.0%}','middle',round(float(np.median(w))*1000),'ms')
# levels of the three voices are judged by the ear; clipping and silence here
print('rms per 5 s',[round(float(np.sqrt((y[k:k+5*sr]**2).mean())),3) for k in range(int(i*sr),len(y)-5*sr,5*sr)])
