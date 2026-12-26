# do bass, second voice and melody begin together? attack of each pitch against the tables; and which pitches sound wrong
import re,sys,numpy as np,librosa
F=985248/(63*312); s=open('/home/ulf/c64dev/amigo/src/breeze.inc').read(); T=lambda a,c:[int(x) for x in re.findall(r'\d+',re.search(a+r'(.*?)'+c,s,re.S)[1])]
D=T('p_dur','p_lead'); L=T('p_lead','p_bass'); B=T('p_bass','p_box'); X=T('p_box','p_drum'); st=np.concatenate([[0],np.cumsum(D)])/F
y,sr=librosa.load(sys.argv[1],sr=22050); sh=int(sys.argv[2]) if len(sys.argv)>2 else 0; i0=np.where(abs(y)>.02)[0][0]/sr
C=np.abs(librosa.cqt(y,sr=sr,hop_length=64,fmin=librosa.midi_to_hz(24),n_bins=72))
for name,V,o in(('melody',L,sh),('bass',B,0),('second voice',X,0)):
    r=[]
    for k,n in enumerate(V):
        if 0<n<255 and k and n+23+o-24<72 and V[k-1]!=n:
            a=int((st[k]+i0)*sr/64); c=C[n+23+o-24,max(0,a-40):a+60]; r.append((int(np.argmax(np.diff(np.convolve(c,np.ones(9)/9,'same')[4:-4])))+4-40)*64/sr*1000)
    print(name,len(r),'start, ms: middle',round(float(np.median(r))),'spread',[round(float(x)) for x in np.percentile(r,[10,90])])
