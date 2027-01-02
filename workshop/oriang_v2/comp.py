"""parts of the ORIGINAL Oriang, by loose piece, color and place. Middle line at X0.
0 skin of face and neck  1 eyes  2 hair  3 cream shirt  4 sash  5 purple collar  6 orange skirt  7 green skirt  8 trousers  9 forearms and hands  10 feet  11 purple sleeves  12 strap  13 black bag"""
import numpy as np
from parts0 import OV,OT,UV,P,T,px,S
X0=0.;OV=OV-[X0,0,0];c=OV[OT].mean(1);R,G,b=px.T;mx,mn=px.max(1),px.min(1)
C=np.full(len(OT),-1)
for i,q in {1:8,2:7,3:6,4:9,5:9,6:10,7:10,8:12,9:11,10:11,11:13,12:1,13:1,14:1,15:1}.items():C[P==i]=q
k=P==0;up=c[:,2]>112
hair=up&((mx<95)|((R>1.9*G)&(b<62)&(R<190)))&((c[:,2]>119)|(np.abs(c[:,0])>5.5)|(c[:,1]>3))
purp=(R>G+22)&(b>G+5)&(c[:,2]>106)&(c[:,2]<118);green=(mx<190)&(mx-mn<38);cream=(mn>140)&(R>b+10)&(mx>185)
skin=(R>G+22)&(G>b+8)&(c[:,2]>111)
C[k]=np.select([hair,purp,skin,cream,green],[2,5,0,3,4],-1)[k]
E={}
for i,t in enumerate(T):
    for x in range(3):E.setdefault(tuple(sorted((t[x],t[(x+1)%3]))),[]).append(i)
nb=[[] for _ in T]
for l in E.values():
    for x in l:nb[x]+=[y for y in l if y!=x]
for _ in range(10):
    N=C.copy()
    for i in np.where(k)[0]:
        q=[C[y] for y in nb[i] if C[y]>=0]
        if not q:continue
        v,m=np.unique(q,return_counts=True)
        if C[i]<0 or m.max()>=2 and C[i] not in v:N[i]=v[m.argmax()]
    C=N
C[C<0]=3;COMP=C
if __name__=='__main__':
    np.savez('comp.npz',COMP=COMP,OV=OV,OT=OT,px=px)
    from mj import out
    CO=np.array([(214,150,105),(255,255,255),(60,60,70),(235,225,205),(120,150,130),(150,30,90),(230,120,30),(90,130,30),(140,30,30),(240,190,140),(240,170,120),(90,20,60),(20,20,20),(90,90,220)])/255
    print({q:int((COMP==q).sum()) for q in range(14)});V=OV[OT].reshape(-1,3);out('t/comp.json',V,np.c_[np.arange(len(V)).reshape(-1,3),-np.ones(len(OT),int)],np.repeat(CO[COMP],3,0))
