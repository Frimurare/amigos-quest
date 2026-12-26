"""the melody of version 2 (only notes of the key on the pulses, small steps) + the short ornaments it lacked; chords checked against the tune 32 bars away"""
from q import *
from melody import melody
FIX={9:'A',41:'A',10:'C',20:'Bm',52:'Bm',28:'Am',46:'Am',55:'Am',42:'F#',12:'E',44:'E',26:'B',58:'B',50:'B',59:'Em',60:'Em',61:'Em',29:'Em',62:'Bm',30:'Bm',70:'Bm',71:'G',72:'G'}
SC={7,9,11,0,2,4,6}
def lead2(G,hs,BARS,chords,CH):
    n=BARS*6; _,_,A=melody(G,hs,BARS); lead=[255]*n; prev=None
    for i in range(n):
        C=CH[chords[i//6]]; best=None
        for s,e,m,v in t:
            if hs(s)!=i or not 62<=m<=88 or v<(62 if i%2 else 42) or (m%12 not in SC and m%12 not in C): continue
            q=v+1.1*(min(m,84)-60)+30*min(e-s,.5)-(.8*abs(m-prev) if prev else 0)
            if i%2==0 and m%12 in C: q+=6
            if best is None or q>best[0]: best=(q,m)
        if best is None or (i%2 and best[1]==prev): lead[i]=0 if i and lead[i-1]!=255 else 255; continue
        lead[i]=prev=best[1]
    v2=lead[:]; add=0
    for i in range(1,n-1):                                  # ornaments: a short note one or two steps from its neighbours
        if lead[i] not in(0,255) or i%2==0: continue
        a=next((x for x in lead[i-1::-1] if 0<x<255),None); z=next((x for x in lead[i+1:i+3] if 0<x<255),None)
        c=[(A[i,m-48]+.6*max([v for s,e,q,v in t if hs(s)==i and q==m],default=0)/100-.09*min(abs(m-(z or a)),abs(m-(a or z))),m) for m in range(59,87) if A[i,m-48]>.3 and (z or a) and min(abs(m-(z or a)),abs(m-(a or z)))<=5]
        if c and max(c)[0]>.45: lead[i]=max(c)[1]; add+=1
    run=0
    for i,x in enumerate(lead):
        run=run+1 if x==0 else 0
        if run>5: lead[i]=255
    return lead,v2,add
