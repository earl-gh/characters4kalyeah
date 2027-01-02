"""Oriang, sheet B: the two printed skirts, the plaid sash, the rolled trousers. The prints are drawn here as shapes in cm of cloth, my own motifs after the sheet: lily leaves, S leaves, buds, a sprout with two curls, vines"""
import json,pickle,numpy as np
from geo_ import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
Z=np.load('rasB.npz');B=np.load('sheetB.npz');nm=[str(x) for x in B['parts']];of=dict(zip(nm,B['of']));I=Z['I'].astype(int);P=Z['part'];V=Z['pos'].astype(float);nr=Z['nr'].astype(float);ao=Z['ao'].astype(float);n=len(P);R=4096;KP=pickle.load(open('parts.pkl','rb'));Q=KP['P'];is_=lambda *a:np.isin(P,[nm.index(x) for x in a])
rng=np.random.default_rng(7);noi=lambda s,q:(lambda a:(a-a.mean())/a.std())(sum(np.sin(q@(rng.normal(size=q.shape[1])/s)+rng.uniform(0,6.3)) for _ in range(9)))
T=Z['T'][Z['t']];w=Z['w'].astype(float);U=np.concatenate([Q[k][4] for k in nm]);q4=B['F'][:,3]>=0;TC=np.r_[U[:,:3],U[q4][:,[0,2,3]]];UV=(TC[Z['t']]*w[...,None]).sum(1)      # place on the cloth in cm
C=np.zeros((n,3));hh=np.zeros(n);RO=np.full(n,.9)
SS=2;D_=36*SS      # dots a cm of the drawing, drawn double and made smaller
CR=(232,198,138);GN=(72,96,26);GD=(42,64,20);GL=(118,136,44);MG=(168,18,82);MD=(112,10,64);PU=(74,28,104);OR=(196,72,10);YL=(214,140,34);WH=(240,226,214)
class Pic:
    def __init__(s,W,H,col):s.W,s.H=W,H;s.im=Image.new('RGB',(int(W*D_),int(H*D_)),col);s.d=ImageDraw.Draw(s.im)
    def poly(s,p,c):
        for o in(-s.W,0,s.W):s.d.polygon([((x+o)*D_,y*D_) for x,y in p],fill=c)
    def line(s,p,wd,c):
        p=np.asarray(p,float);wd=np.broadcast_to(wd,len(p));t=nz(np.gradient(p,axis=0));m=np.c_[-t[:,1],t[:,0]];s.poly(np.r_[p+m*wd[:,None]/2,(p-m*wd[:,None]/2)[::-1]],c)
    def shape(s,p,c,o=.085):      # a shape with a pale wax line round it
        p=np.asarray(p,float)
        for k in(-s.W,0,s.W):
            q=[tuple(x) for x in (p+[k,0])*D_];s.d.polygon(q,fill=c);s.d.line(q+q[:2],fill=CR,width=int(o*2*D_*.62),joint='curve')
def leaf(x,y,a,l,wd,bend=0.,n=26,fat=.42):      # from the stalk at x,y toward angle a (0 right, 90 up)
    t=np.linspace(0,1,n);an=np.radians(a)+bend*(t-.0);dx=np.cos(an)*l/n;dy=-np.sin(an)*l/n;c=np.c_[x+np.cumsum(dx),y+np.cumsum(dy)];tg=nz(np.gradient(c,axis=0));m=np.c_[-tg[:,1],tg[:,0]];h=np.sin(np.pi*t**fat*1.0)**1.0*(1-t**6*.3);h=np.where(t<1e-6,0,h)*wd/2;return np.r_[c+m*h[:,None],(c-m*h[:,None])[::-1]],c
def drawleaf(p,x,y,a,l,wd,bend=0,col=GN,vein=GL,hi=None):
    s,c=leaf(x,y,a,l,wd,bend);p.shape(s,col)
    if hi:p.line(c[3:-4]+[0,.10*wd],np.linspace(.22,.05,len(c)-7)*wd,hi)
    if vein:p.line(c[2:-3],np.linspace(.09,.03,len(c)-5),vein)
def curve2(P,n=60):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(s,P)(np.linspace(0,s[-1],n))
def ribbon(p,P,wd,col,hi=None):
    c=curve2(P);wd=np.interp(np.linspace(0,1,60),np.linspace(0,1,len(wd)),wd);t=nz(np.gradient(c,axis=0));m=np.c_[-t[:,1],t[:,0]];p.shape(np.r_[c+m*wd[:,None]/2,(c-m*wd[:,None]/2)[::-1]],col)
    if hi:p.line(c[4:-4]+m[4:-4]*wd[4:-4,None]*.18,wd[4:-4]*.24,hi)
def bud(p,x,y,a,l,col=MG,dk=MD):
    drawleaf(p,x,y,a,l,l*.52,.35,col,None);s,c=leaf(x,y,a,l*.8,l*.2,.35);p.line(c[3:-2],.07,(236,170,190));p.line(c[5:-6]+[l*.10,0],.05,(236,170,190));drawleaf(p,x,y,a+180,l*.34,l*.16,.6,GN,None)
def border(p,y0,seed):      # hem band: pale line, wave, nested roofs, small marks. y0 = its upper edge, 2.9 high
    r=np.random.default_rng(seed);W=p.W;n_=int(round(W/2.95));L=W/n_;h=2.9;x=np.linspace(0,W,1600);ph=x/L*2*np.pi;f=np.sin(ph)+.16*np.sin(3*ph);p.line(np.c_[x,y0+h/2+.70*f],.15,WH)
    for i in range(n_):
        for up in(0,1):
            xc=L*(i+(.25 if up else .75));d=1 if up else -1;mid=y0+h/2
            for k,(a,ap) in enumerate(((.60,.10),(.30,-.28))):
                q=np.array([[xc-a,mid+d*(ap-a*.95)],[xc+r.normal()*.03,mid+d*ap],[xc+a,mid+d*(ap-a*.95)]]);p.line(np.r_[np.linspace(q[0],q[1],8),np.linspace(q[1],q[2],8)[1:]],.095-.02*k,WH)
            if r.random()<.8:p.line(np.array([[-.12,0],[.12,.05]])+[xc,mid+d*1.12],.08,(214,196,214))
        for u in(0,.5):p.line(np.array([[-.10,-.16],[.10,.16]])+[L*(i+u)+.02,y0+h/2+(.8 if u else -.8)],.07,(214,196,214))
def skirtA(W,H,hem):
    p=Pic(W,H,OR);r=np.random.default_rng(4);n_=4;L=W/n_;v=hem-4.75
    for i in range(140):      # brushed lines of the wax
        x,y,a=r.uniform(0,W),r.uniform(1,v-.5),r.uniform(-.5,.5);p.line([(x,y),(x+a*.5,y+.45),(x+a,y+.9)],.05,(222,116,40) if r.random()<.6 else (158,54,8))
    for i in range(n_):
        o=i*L;mir=1 if i%2==0 else -1;X=lambda x:o+L/2+mir*x;A=lambda a:a if mir>0 else 180-a;b=lambda q:q*mir
        # sprout with two curls on the green line, two crescents over it
        for s in(1,-1):ribbon(p,[(X(0),v+.1),(X(.9*s),v-1.3),(X(2.2*s),v-1.75),(X(2.75*s),v-1.0),(X(2.1*s),v-.62),(X(1.7*s),v-1.0)],[.9,.75,.5,.42,.32,.12],GN,GL)
        drawleaf(p,X(0),v-1.0,90,2.0,.55,0,GN,GL);ribbon(p,[(X(-2.6),v-1.7),(X(-3.4),v-3.0),(X(-2.6),v-4.3),(X(-1.2),v-4.3)],[.2,.75,.65,.1],PU,(150,96,160));ribbon(p,[(X(-1.1),v-2.9),(X(-1.5),v-4.6),(X(-2.8),v-5.9),(X(-4.1),v-6.1)],[.35,.6,.5,.1],(206,120,44),(238,178,90))
        # big S leaf with its crescent
        ribbon(p,[(X(3.0),v-6.3),(X(3.9),v-7.7),(X(2.6),v-9.6),(X(1.3),v-11.7),(X(2.0),v-13.6),(X(4.0),v-14.2)],[.15,1.15,1.5,1.55,1.15,.1],GN,GL);ribbon(p,[(X(2.4),v-7.6),(X(.7),v-8.9),(X(-.7),v-10.9),(X(-1.1),v-13.0)],[.12,.85,.85,.1],PU,(150,96,160))
        # lily: a stalk with five leaves
        ribbon(p,[(X(8.6),v-5.5),(X(9.5),v-6.4),(X(9.9),v-8.2),(X(10.6),v-9.7)],[.12,.42,.55,.6],GN,None)
        for a,l,wd,bd in((118,5.6,1.7,.35),(80,5.4,1.35,-.2),(58,5.0,1.0,.3),(20,3.8,1.0,.3),(-14,2.6,1.1,.4),(150,3.0,1.2,-.4)):drawleaf(p,X(10.4),v-9.3,A(a),l,wd,b(bd),GN,GL,GD)
        # buds and loose leaves
        bud(p,X(6.6),v-7.0,A(95),4.0);bud(p,X(11.8),v-1.6,A(118),3.5);bud(p,X(-7.0),v-1.5,A(68),3.6);drawleaf(p,X(-5.2),v-5.3,A(38),2.0,.8,.3,MD,(220,130,150))
        for x,y,a,l,wd,c_ in((14.6,3.0,108,3.0,1.3,GN),(15.4,2.7,70,2.2,.9,GN),(8.0,1.3,150,2.3,.9,GN),(8.2,1.4,35,1.5,.6,GN),(-4.6,1.5,95,2.2,1.0,GD),(-10.2,2.4,75,3.0,1.2,GN),(-3.9,5.0,118,4.0,1.1,GN),(-15.2,6.0,60,3.4,1.2,GN),(14.8,7.6,130,2.6,.9,GN),(5.4,3.9,40,1.3,.5,GN),(-14.4,2.0,100,2.1,.8,PU),(15.8,11.5,150,3.4,1.2,GN),(-3.4,9.5,100,2.6,.9,GN),(-.6,15.2,60,2.6,.9,GN),(7.0,13.6,80,2.8,1.2,GN)):drawleaf(p,X(x),v-y,A(a),l,wd,b(.35),c_,GL if c_!=PU else (160,110,170),None)
        # fern to the other side
        ribbon(p,[(X(-7.4),v-6.2),(X(-8.0),v-7.8),(X(-9.6),v-9.0),(X(-10.4),v-10.8)],[.12,.45,.5,.4],GN,None)
        for a,l,wd in((90,4.2,1.2),(50,4.8,1.2),(22,4.6,1.0),(132,4.0,1.1),(165,3.6,1.0),(205,2.6,.8)):drawleaf(p,X(-10.3),v-10.2,A(a),l,wd,b(.25),GN,GL,GD)
        for k in range(9):x,y=r.uniform(-L/2,L/2),r.uniform(1.2,14);p.shape(np.c_[X(x)+.17*np.cos(np.linspace(0,6,9)),v-y+.13*np.sin(np.linspace(0,6,9))],(150,50,10),.05)
    p.poly([(0,v),(W,v),(W,v+.95),(0,v+.95)],(76,92,24));p.poly([(0,v+.95),(W,v+.95),(W,v+3.95),(0,v+3.95)],(72,20,104));x=np.linspace(0,W,50)
    for y in(v,v+.98,v+3.93):p.line(np.c_[x,x*0+y],.13,(228,176,112))
    border(p,v+1.0,2);p.poly([(0,v+4.0),(W,v+4.0),(W,H),(0,H)],(176,92,50));return p
def skirtB(W,H,hem):
    p=Pic(W,H,(66,84,18));r=np.random.default_rng(9);n_=4;L=W/n_;v=hem-4.75;BR=(150,62,18);YE=(206,132,30)
    for i in range(170):x,y,a=r.uniform(0,W),r.uniform(1,v-.5),r.uniform(-.6,.6);p.line([(x,y),(x+a*.5,y+.45),(x+a,y+.9)],.05,(96,112,34) if r.random()<.6 else (44,62,14))
    x=np.linspace(0,W,1200);c=np.c_[x,v-4.3-1.7*np.sin(x/L*2*np.pi*2)-.3*np.sin(x/L*2*np.pi*5+1)];wd=.42+.12*np.sin(x/L*2*np.pi*3)
    p.line(c,wd+.2,CR);p.line(c,wd,BR);p.line(c+[0,-.06],.1,(214,130,90))
    for i in range(n_):
        o=i*L
        for j in range(4):
            xs=o+L*(j+.5)/4;ys=np.interp(xs,x,c[:,1]);s=1 if j%2==0 else -1
            # a curl of the vine with a leaf or a round fruit at its end
            ribbon(p,[(xs,ys),(xs+1.0,ys-1.5*s),(xs+2.4,ys-2.3*s),(xs+3.4,ys-1.5*s),(xs+2.7,ys-.7*s)],[.42,.36,.3,.26,.1],BR,(214,130,90))
            if j==1:
                s_,_c=leaf(xs-1.4,ys-.3,118,4.6,2.0,.2);p.shape(s_,YE);p.line(_c[3:-4],.10,BR);p.line(_c[5:-8]+[.4,0],.5,(188,84,28))
            elif j==3:
                for a in(75,110,145,40):drawleaf(p,xs-1.6,ys+.6,a,2.6,1.0,.2,YE,BR)
            else:
                for k,(dx,dy,q) in enumerate(((-1.6,-2.4,.62),(-2.5,-1.5,.42),(-.6,-3.3,.45))):t=np.linspace(0,2*np.pi,20);p.shape(np.c_[xs+dx+q*.85*np.cos(t),ys+dy*s+q*np.sin(t)],BR if k%2 else YE,.07);p.line([(xs+dx,ys+dy*s-q*.4),(xs+dx+.05,ys+dy*s+q*.4)],.07,CR)
            drawleaf(p,xs+3.7,ys+2.0*s,60*s+90,1.7,.7,.4,YE,BR);drawleaf(p,xs-3.2,ys+2.1*s,100*s,1.8,.8,-.4,BR,YE)
            for k in range(3):a=r.uniform(0,6.3);q=(xs+r.uniform(-4,4),v-r.uniform(.8,9.5));p.line([(q[0],q[1]),(q[0]+.5*np.cos(a),q[1]+.5*np.sin(a))],.07,(170,150,70))
        for j in range(3):xs=o+L*(j+.3)/3;drawleaf(p,xs,v-9.6,80+20*j,2.8,1.1,.3,YE,BR);bud(p,xs+4,v-8.2,100,2.6,BR,BR)
    p.poly([(0,v),(W,v),(W,v+.95),(0,v+.95)],(176,74,20));p.poly([(0,v+.95),(W,v+.95),(W,v+3.95),(0,v+3.95)],(82,16,96));x=np.linspace(0,W,50)
    for y in(v,v+.98,v+3.93):p.line(np.c_[x,x*0+y],.13,(228,176,112))
    border(p,v+1.0,5);p.poly([(0,v+4.0),(W,v+4.0),(W,H),(0,H)],(176,92,50));return p
for k,f in(('skA',skirtA),('skB',skirtB)):
    S=KP['SKI'][k[-1]];W=S['u'][-1];hem=S['v'][-1]+.0;p=f(W,hem+2.2,hem);im=np.asarray(p.im.resize((p.im.width//SS,p.im.height//SS),Image.LANCZOS)).astype(float);p.im.resize((p.im.width//6,p.im.height//6),Image.LANCZOS).save(f't/print_{k}.png')
    m=np.where(is_(k))[0];u,v=UV[m,0]%W,-UV[m,1];g=lambda a:nd.map_coordinates(a,[(v*D_/SS-.5).clip(0,im.shape[0]-1),(u*D_/SS-.5)],order=1,mode='nearest');c=np.stack([g(im[...,j]) for j in range(3)],1);lin=(v>hem+.35)
    c=c*(1+.02*noi(4,V[m])+.018*noi(.35,V[m]))[:,None];c=np.where(lin[:,None],c*.72,c);C[m]=c;RO[m]=.86
    for d_,a_ in((hem-.35,.35),(hem-.78,.30)):kk=np.exp(-((v-d_)/.10)**2)*sm((np.sin(u*2*np.pi/.6)+.3)/.3);C[m]=C[m]*(1-a_*kk[:,None])+np.array([226,160,110.])*a_*kk[:,None]
    hh[m]+=.05*np.exp(-((v-hem+.05)/.25)**2)+.004*noi(.3,V[m])
# ---- plaid sash: woven gray with soft green bands both ways, thin pale lines between
import pleat
m=np.where(is_('sash'))[0];s,q=UV[m].T;v=V[m];X_=Q['sash'];nw=KP['SA']['nw'];nu=KP['SA']['nu'];SL=float(UV[m,0].max());per=lambda x,L:(x+L/2)%L-L/2;band=lambda x,c,w_,e=.35:sm((w_-np.abs(x-c))/e+.5)
uu=s/SL;vv=np.clip(q/23,0,1);rg=pleat.ridge(uu,vv);dp=pleat.depth(uu,vv);nb=noi(2.2,v);ns_=noi(.7,v)
# gray with a breath of lavender; soft green bars across the folds, a thinner green line along two of them, both washed out in places
c=np.array([142,134,130.])*(1+.018*noi(3.,v)+.010*ns_)[:,None];cr=band(per(s+.8*np.sin(q*.7)-3.4,9.2),0,.95,1.0)*(.86+.08*nb.clip(-1,1));t=pleat.t_(uu,vv);al=(band(t,.92,.10,.12)+band(t,2.9,.10,.12))*(.60+.08*nb.clip(-1,1))
k=(1-(1-.62*cr.clip(0,1))*(1-.50*al.clip(0,1)))[:,None];c=c*(1-k)+np.array([44,92,64.])*k
wl=np.exp(-((np.abs(per(s+.8*np.sin(q*.7)-3.4,9.2))-2.0)/.16)**2)*.22;c=c+(np.array([176,164,158.])-c)*wl[:,None]
va=(1-rg)**1.6*dp;hi=sm((rg-.72)/.28)*dp;c*=(1-.30*va)[:,None]*(1-va[:,None]*np.array([.0,.03,.0]));c=c+(c*1.10-c)*hi[:,None]
fi=np.sin(t*2*np.pi*3.3+2.*np.sin(uu*9)+nb);c*=(1+.035*fi)[:,None];tw=np.sin(s*2*np.pi/.22)*np.sin(q*2*np.pi/.22);c*=(1+.03*tw)[:,None];ed=np.exp(-(np.minimum(np.abs(q),np.abs(q-23))/.35)**2);c*=(1-.14*ed)[:,None];C[m]=c;RO[m]=.95;hh[m]+=.008*tw+.03*ed+.035*fi
# ---- trousers: dark red cotton, the roll shows its paler inner side
m=np.where(is_('pants'))[0];v=V[m];PI=KP['PI'];vi=T[m]-of['pants'];cu=(PI['cuff'][vi]*w[m]).sum(1);c=np.array([116,23,27.])*(1+.015*noi(5,v)+.008*noi(.4,v))[:,None];k=sm((cu-.5)/.1)[:,None];c=c*(1-k)+np.array([140,42,38.])*(1+.015*noi(4,v)+.008*noi(.35,v))[:,None]*k
sx=np.sign(v[:,0]);z=v[:,2];cx=np.interp(z,[8,39,73],[19.,12.6,7.6]);a_=np.arctan2(v[:,0]*sx-cx,-(v[:,1]-.4));sd=(a_-np.pi/2)*8.8;on_=(z<62);k=np.exp(-(sd/.09)**2)*on_;c*=(1-.30*k)[:,None];hh[m]-=.06*k;dash=lambda t:sm((np.sin(t*2*np.pi/.62)+.35)/.35);k=np.exp(-((sd-.45)/.07)**2)*dash(z)*on_*(cu<.5);c=c*(1-.6*k[:,None])+np.array([168,84,66.])*.6*k[:,None]
for z0 in(21.4,16.4):k=np.exp(-((z-z0-.0)/.07)**2)*dash(a_*8.8)*(cu>.5)*(nr[m,2]<.7);c=c*(1-.55*k[:,None])+np.array([178,96,76.])*.55*k[:,None];hh[m]-=.05*np.exp(-((z-z0)/.14)**2)*(cu>.5)
# long slanting folds, traced from the sheet: angle round the leg (0 front, 90 outside), height, to angle, height, half width, depth
adg=np.degrees(a_);FO=((-62,52,8,41,1.0,1.),(-72,45,2,35.5,1.1,1.),(72,50,22,40,.9,.8),(82,34,24,29,.9,.9),(-52,31.5,14,27.5,.8,.8),(18,33.5,66,26.5,.8,.8),(118,51,172,41,1.1,.9),(-112,47,-172,38,1.1,.9),(112,35,164,29,.9,.9),(-122,33,-166,28,.9,.7),(58,45,112,37,1.0,.8),(-95,39,-60,30,.9,.7))
sg=np.zeros(len(v));lt=np.zeros(len(v))
for i_,(a0,z0,a1,z1,wi_,dp_) in enumerate(FO):
    a0,a1=a0+4*sx*((i_%3)-1),a1-5*sx*((i_%2)-.5);da=((adg-a0+180)%360-180)*.150;dz=z-z0;lx=(((a1-a0+180)%360-180)*.150);lz_=z1-z0;ln=np.hypot(lx,lz_);lx,lz_=lx/ln,lz_/ln;t_=(da*lx+dz*lz_)/ln;p_=(dz*lx-da*lz_)*np.sign(lx)+.7*np.sin(np.clip(t_,0,1)*np.pi)*(1 if i_%2 else -1);tp=sm(t_/.25)*sm((1-t_)/.35);sg=np.maximum(sg,dp_*tp*np.exp(-(p_/(wi_*.62))**2));lt=np.maximum(lt,dp_*tp*np.exp(-((p_-wi_*1.25)/(wi_*.7))**2))
fr_=(cu<.5)*1.;c*=(1-.14*sg*fr_)[:,None];c=c+(c*1.06-c)*(lt*fr_*(1-sg))[:,None];hh[m]-=.10*sg*fr_
C[m]=c;RO[m]=.93
# ---- to the sheet
k=np.zeros((R,R),bool);k[I[:,0],I[:,1]]=1;dt,(IY,IX_)=nd.distance_transform_edt(~k,return_indices=True);MK=dt<14
def put(v,fill):v=v.reshape(n,-1);o=np.zeros((R,R,v.shape[1]),np.float32);o[I[:,0],I[:,1]]=v;return np.where(MK[...,None],o[IY,IX_],np.array(fill,np.float32))
import film as FM
ck=is_('sash','pants','skA','skB');C=FM.wantf(C.clip(2,247),1.45)
# folds: soft shade in the valleys of the skirts, a breath of light on the ridges
for k_ in('skA','skB'):
    X=Q[k_][0];S=KP['SKI'][k_[-1]];g=X[:S['R']*72].reshape(-1,72,3);r=np.hypot(g[...,0],g[...,1]+.6);f=np.fft.rfft(r,axis=1);f[:,4:]=0;d=r-np.fft.irfft(f,72,axis=1);d=np.r_[d.ravel(),np.tile(d[-1],3)][:len(X)];m=np.where(is_(k_))[0];q=(d[T[m]-of[k_]]*w[m]).sum(1);va=sm((-q-.40)/1.15);C[m]*=(1.+.10*sm(q/.9))[:,None]*(1-va[:,None]*np.array([.26,.32,.34]))
sh=.74+.26*np.clip(ao/.85,0,1);C*=sh[:,None]*(np.array([1,1,1.])+(1-sh)[:,None]*np.array([.08,-.02,.02]));im=put(C,(120,60,40));Image.fromarray(im.clip(0,255).astype(np.uint8)).save('site/a2.png')
hb=nd.gaussian_filter(put(hh,0.)[...,0],.9);yy,xx=np.mgrid[0:R,0:R];hb+=.0025*(np.sin(xx*np.pi/2)*np.sin(yy*np.pi/2))*MK
gy,gx=np.gradient(hb);gy=-gy;TU=Z['TU'];Vv=B['V'];Tt=Z['T'];e1,e2=Vv[Tt[:,1]]-Vv[Tt[:,0]],Vv[Tt[:,2]]-Vv[Tt[:,0]];a,b=TU[:,1]-TU[:,0],TU[:,2]-TU[:,0];Dt=a[:,0]*b[:,1]-a[:,1]*b[:,0];Dt=np.where(np.abs(Dt)<1e-14,1e-14,Dt)[:,None];cu=np.linalg.norm((e1*b[:,1:2]-e2*a[:,1:2])/Dt,axis=1)/R;cv=np.linalg.norm((e2*a[:,:1]-e1*b[:,:1])/Dt,axis=1)/R;sc=put(np.c_[np.clip(cu[Z['t']],.01,1),np.clip(cv[Z['t']],.01,1)],(.05,.05))
nx,ny=np.clip(-gx/sc[...,0],-1.4,1.4),np.clip(-gy/sc[...,1],-1.4,1.4);N=np.stack([nx,ny,np.ones_like(nx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);Image.fromarray(((N+1)*127.5).round().astype(np.uint8)).resize((2048,2048),Image.BOX).save('site/n2.png');Image.fromarray((put(RO,.9)[...,0].clip(0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BOX).save('site/r2.png');print('painted B')
