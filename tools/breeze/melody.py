"""the melody: for every half pulse the note that is struck, from basic-pitch and from the sound itself -> melody.json
Best path over the whole tune: strong attack, high in the chord, small steps. Half tones outside the key stay, they are the ornament."""
from q import *
import librosa,json,warnings; warnings.filterwarnings('ignore')
def melody(G,hs,BARS):
    y,sr=librosa.load('tonal.wav',sr=22050); H=256; LO=48
    C=np.abs(librosa.cqt(y,sr=sr,hop_length=H,fmin=librosa.midi_to_hz(LO),n_bins=60)); ref=np.percentile(C,99)
    n=BARS*6; gt=[]
    for i in range(BARS*3): gt+=[G[i+1],G[i+1]+(G[i+2]-G[i+1])*2/3]
    A=np.zeros((n,60)); V=np.zeros((n,60)); K=np.zeros((n,60))
    for i,x in enumerate(gt):
        a=max(4,int(x*sr/H)); A[i]=np.maximum(0,C[:,a+2:a+11].mean(1)-C[:,max(0,a-9):a-2].mean(1))/ref; K[i]=C[:,a+2:a+11].mean(1)/ref
    for s,e,m,v in t:
        i=hs(s)
        if 0<=i<n and LO<=m<LO+60: V[i,m-LO]=max(V[i,m-LO],v/100)
    S=np.zeros((n,60))+-9
    for i in range(n):
        for k in range(11,39):                             # B3-D6
            a=min(A[i,k],1.2)
            if V[i,k]<.35 and a<.3: continue
            if k+0>=12 and A[i,k-12]>1.8*A[i,k] and V[i,k]<.5: a*=.4       # only an overtone
            if k>=23 and V[i,k-12]>V[i,k]+.12 and A[i,k-12]>1.1*A[i,k] and V[i,k]<.55: a*=.6
            S[i,k]=min(a,.8)+.6*V[i,k]+.05*(min(k,30)-12)      # several notes at once: the melody is on top
    strong=np.array([max(A[i,11:39].max(),0) for i in range(n)])
    # a half pulse without a new note costs what was struck there
    NONE=60; D=np.full((n,61),-1e9); P_=np.zeros((n,61),int); last=np.zeros((n,61),int)
    D[0,:60]=S[0]; D[0,60]=0; last[0,:60]=np.arange(60); last[0,60]=26
    for i in range(1,n):
        rest=.95 if i%2 else .75
        for k in range(61):
            if k<60 and S[i,k]<0: continue
            if k<60: j=D[i-1]-.028*np.minimum(np.abs(last[i-1]-k),14); val=S[i,k]
            else: j=D[i-1].copy(); val=rest
            q=int(j.argmax()); D[i,k]=j[q]+val; P_[i,k]=q; last[i,k]=k if k<60 else last[i-1,q]
    k=int(D[-1].argmax()); o=[]
    for i in range(n-1,-1,-1): o.append(0 if k==60 else k+LO); k=P_[i,k]
    o=o[::-1]; box=[]                                     # the second voice: what else is struck there
    for i in range(n):
        c=[(A[i,k]+.6*V[i,k]-(.35 if o[i] and (k+LO-o[i])%12==0 else 0),k+LO) for k in range(5,29) if V[i,k]>=.45 and A[i,k]>.25 and k+LO!=o[i] and (not o[i] or k+LO<o[i])]
        box.append(max(c)[1] if c else 0)
    return o,box,A
