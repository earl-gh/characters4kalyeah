"""makes jopay.js: the shirt and shorts code of the third hero at Jopay's own heights, the hair code of the first hero at her heights,
the arms that also keep clear of the creature bag, and bagswing.js (bag and strap). No ribbons, no goggles"""
import re,sys
W='/home/user/characters4kalyeah/workshop/inggo/work/';I=open(W+'inggo.js').read().split('\n');N=open('../nrd/site/narda.js').read().split('\n')
s='\n'.join(I[:131]);
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
s=s.replace('InggoHero','JopayHero');R('class Inggo extends','class Jopay extends');R('// Inggo on the motion code. Bones, hands, blink, brows and the slingshot come from the shared hero; the sando, the denim shorts and the two ribbons are his own','// Jopay on the motion code. Written by mkhero.py. Bones, hands, blink, brows and the slingshot come from the shared hero')
s=re.sub(r'// ribbons: steps.*\nconst RT=.*\n','',s)
R("this.hair={reset:()=>{this.ho=this.bo=null}};","this.hair=new Hair(N);")
R('z<81?sm(cl((81-z)/9,0,1)):z>84.5?.35*sm(cl((z-84.5)/6,0,1))*(1-sm(cl((z-106)/8,0,1)))','z<87?sm(cl((87-z)/7,0,1)):z>90?.35*sm(cl((z-90)/6,0,1))*(1-sm(cl((z-114)/8,0,1)))')
R('z<80,S.of.filter(i=>V0[i*3+2]>58','z<86,S.of.filter(i=>V0[i*3+2]>70');R("z<66,own('leg',(x,y,z)=>z>38)","z<79,own('leg',(x,y,z)=>z>50)")
R('z>98&&x>14.6','z>100&&x>14.6');R('z>98&&x<-14.6','z>100&&x<-14.6');R('T.p0[i*3+2]>98','T.p0[i*3+2]>104');R('V0[i*3+2]>100)','V0[i*3+2]>102)')
R("z<126.5&&z>119","z<139&&z>129");R('z<81.4&&y<-8','z<87.4&&y<-8');R('(81.4-z)/1.5','(87.4-z)/1.5');R('(c.p0[j+2]-109)/6','(c.p0[j+2]-116)/6');R('(c.p0[j+2]-108)/6','(c.p0[j+2]-115)/6')
R('LS=[2.5,4.5,6.5]','LS=[1.5,2.8,4.1]');R('72.6','81.0',2);R('S.p0[i*3+2]>77.5','S.p0[i*3+2]>84');R('(u-2.5)/2,0,2)','(u-1.5)/1.3,0,2)');R('pz:78.5','pz:85.2')
R("names[0]=='chest'&&z>100?1-sm(cl((Math.abs(x)-14.3)/1.5,0,1)):1","1");R('1004','this.D.nt',5) if s.count('1004')==5 else R('1004','this.D.nt',s.count('1004'))
R("V[i*3+2]<92||V[i*3+2]>125","V[i*3+2]<98||V[i*3+2]>131")
R("Q.h.push(z)})","Q.h.push(Math.max(z,-.09)+.13)})");R("p[2]>57&&p[2]<78","p[2]>62&&p[2]<87");R("V[i*3+2]<58)","V[i*3+2]<62)")
R("V[i*3+2]<83","V[i*3+2]<89");R("V[i*3+2]>61)","V[i*3+2]>73)");R("-76.2)/2.2","-83.4)/1.8");R("V[i*3+2]>61.5","V[i*3+2]>73.5");R("V[i*3+2]<94&&V[i*3+2]>70","V[i*3+2]<100&&V[i*3+2]>79");R("z<72?70:30","z<83?70:30");R("(V[o+2]-72.8)/2","(V[o+2]-81.4)/1.4");R("-68)/5","-76)/5")
R("z>68||S.p0","z>80||S.p0");R("(68-z)/15","(80-z)/15");R("(70-z)/10","(82-z)/10")
R("V[i*3+2]<A[2]-24","V[i*3+2]<A[2]-22")
R("this.joint&&this.joint();this.swing(dt)}","this.joint&&this.joint()}")
R("this.bones(B,dt,gz);this.chin(dt);this.hull(dt);this.arms(dt);","this.bones(B,dt,gz);this.chin(dt);this.hull(dt);this.dt_=dt;this.creature(dt);this.arms(dt);this.yield_(dt);")
R("this.bones(B,dt,gz);","B.R.bag_root=B.R.bag_01=B.R.bag_02=B.R.pelvis;this.bones(B,dt,gz);")
R("super.hems(w);this.hide();this.pockets()","super.hems(w);this.hide();this.pockets();this.lining();this.strap();this.hipin();this.tuck();this.layhair()")
R("pull:1};C.neck","pull:0};C.neck")
# her shorts are short: when the thigh comes up the front has slack and goes along toward the knee, so the cuff shows in front of the tee
R("*sm(cl((82-z)/10,0,1))}}","*sm(cl((82-z)/10,0,1))+t[c]*fk2*sm(cl((4-S.p0[j+1])/9,0,1))*sm(cl((82-z)/13,0,1))}}")
R("bk=mv(this.R[X['thigh_'+q]],[0,1,0]);","bk=mv(this.R[X['thigh_'+q]],[0,1,0]),fk2=sm(cl((Math.atan2(-tp[1],-tp[2])/D2-32)/42,0,1))*6.6+sm(cl((Math.atan2(-tp[1],-tp[2])/D2-75)/40,0,1))*4.0;")
# she wears sleeves: like the first hero, no web of skin at the armpit (it blew the upper arm up by 42 percent)
R("wi:14,cdp","wi:0,cdp")
# methods still needed from the third hero and from the first
chin=next(l for l in I if l.startswith('  chin(dt)'))
a=next(i for i,l in enumerate(N) if l.startswith('  arms(dt)'));b=next(i for i,l in enumerate(N) if l.startswith('  // the berry pouch: one stiff'));arms='\n'.join(N[a:b])
def A_(x,y):
    global arms
    assert arms.count(x)==1,x;arms=arms.replace(x,y)
A_("r+T.pp-pd(x),","r+T.pp-pd(x),q=='l'?r+BS.ar-this.offBag(x):0,");A_("p0*=1-sm(q=='l'?S.wl:S.wr)}","p0*=1-sm(q=='l'?S.wl:S.wr)}let pB=0;if(q=='l')for(const[p,r]of pt)pB=Math.max(pB,r+BS.ar-this.offBag(p));p0=Math.max(p0,pB);Z.g=Z.g||0;Z.g+=(sm(cl(pB/1.2,0,1))-Z.g)*(1-Math.exp(-dt*(pB>.1?30:7)));");A_("const fr0=this.sh?1-sm(q=='l'?this.sh.wl:this.sh.wr):1,","const fr0=Math.max(Z.g,this.sh?1-sm(q=='l'?this.sh.wl:this.sh.wr):1),");A_("o<=T.arm+.1;o+=T.arm/5||99","o<=AM(q)+.1;o+=AM(q)/7");A_("const c=o+f*T.fw","const c=o+(q=='l'?1.1:1)*f*T.fw")
h0=next(i for i,l in enumerate(N) if l.startswith('class Hair{'));h1=next(i for i,l in enumerate(N) if l.startswith('const mixv3'));hair='\n'.join(N[h0:h1])
def H_(x,y,n=1):
    global hair
    assert hair.count(x)==n,(hair.count(x),x);hair=hair.replace(x,y)
H_("D.part[i]=='shirt'","D.part[i]=='tank'");H_("z>86&&z<119&&(y>1||z>108&&y>-5)&&Math.abs(x)<22","z>104&&z<130&&(y>1||z>116&&y>-6)&&Math.abs(x)<25");H_("V[i*3+2]<121","V[i*3+2]<138");H_("(121-V[i*3+2])/5","(138-V[i*3+2])/6")
pt=next(l for l in N if l.startswith('const ptri='))
dl=len(I);j=next(i for i,l in enumerate(I) if l.startswith('// nearest place on a triangle'))
out=s+'\n'+chin+'\n'+arms+'\n'+open('bagswing.js').read()+'\n}\nObject.assign(G,{JopayHero:Jopay,JopaySet:JT,JopayBag:BS});\n})(typeof window!=\'undefined\'?window:globalThis);\n'
head,rest=out.split('class Jopay extends',1);out=head+"const {swing,slerp,spr,wrap,angv,mix}=G.KidMath,SKT=G.NardaSkirt,AM=q=>q=='l'?BS.arm:SKT.arm;\n"+pt+'\n'+open('bagset.js').read()+'\n'+hair+'\nclass Jopay extends'+rest
open('jopay.js','w').write(out)
d=open(W+'drape.js').read();x="const SET={";assert d.count(x)==1
d=d.replace(x,x+"""
  // Jopay: a wide tee to the hip, denim that is stiff, and a rolled cuff that stays round
  jop:[{p:'shorts',hard:3.2,z0:76.5,z1:60,N:4,A:.45,ax:s=>[s*12.5,1.2],legs:1,un:[],grip:.8,gap:.45,leg:[8.0,7.3,.45],cmp:.97,even:3,bend:.5,f:[1.1,4.2],top:0,lvl:2,zs:78.5,mx:2.5,ex:1.01},
       {p:'tank',ease:[101,122,10],z0:86,z1:80.8,N:9,A:1.0,ax:()=>[0,1.0],un:['shorts'],gap:.5,leg:[7.7,5.0,1.1],cmp:.985,even:3,f:[2.3,.7],top:0,lvl:2,zs:89,mx:4,ex:1.04}],""");# Jopay's body is closed inside the clothes, so no second thigh is put on the top of the leg, and the skin starts to give way a little above the higher hem
for x,y in(("lg=F.filter(f=>part[f[0]]=='leg'&&f[0]<n0)","lg=F.filter(f=>/^(leg|hips)$/.test(part[f[0]])&&f[0]<n0)"),("if(thigh.length)for(let i=0;i<n0;i++)if(part[i]=='leg'&&X[i][2]>50)this.th.push([i,sm(cl((X[i][2]-50)/4,0,1))])","for(let i=0;i<n0;i++)if(part[i]=='leg'&&X[i][2]>56)this.th.push([i,sm(cl((X[i][2]-56)/4,0,1))])"),("&&X[e[0]][2]>45&&","&&X[e[0]][2]>45&&X[e[0]][2]<90&&")):
    assert d.count(x)==1,x;d=d.replace(x,y)
# what is pushed under the denim takes its neighbours along, so the thigh stays round there
x="      if(s.legs)for(const[i,tw]of this.th)for(let r=0;r<2;r++){";assert d.count(x)==1
d=d.replace(x,'''      let TP=null;if(s.legs){if(!this.tn){const T=h.T,id=new Map,of=[],nb=[],g=i=>{const k=[0,1,2].map(e=>Math.round(X[i][e]*200)).join();if(!id.has(k)){id.set(k,of.length);of.push([]);nb.push(new Set)}return id.get(k)};this.tm=new Map;h.part=h.part||0;const pt=h.D.part;for(let t=0;t<T.length;t+=3)if(/^(leg|hips)$/.test(pt[T[t]])&&X[T[t]][2]>44){const q=[0,1,2].map(e=>{const i=T[t+e],k=g(i);of[k].includes(i)||of[k].push(i);this.tm.set(i,k);return k});for(let e=0;e<3;e++){nb[q[e]].add(q[(e+1)%3]);nb[q[e]].add(q[(e+2)%3])}}this.tn={of,nb:nb.map(q=>[...q])}}TP=new Map;for(const i of this.tm.keys())TP.set(i,[pos[i*3],pos[i*3+1],pos[i*3+2]])}
'''+x)
y="      if(s.p!='shorts'){if(!this.tail)";assert d.count(y)==1
d=d.replace(y,'''      if(TP){const{of,nb}=this.tn,n=of.length;let D=of.map(o=>{const i=o[0],p=TP.get(i);return[pos[i*3]-p[0],pos[i*3+1]-p[1],pos[i*3+2]-p[2]]});for(let r=0;r<4;r++)D=D.map((v,k)=>{const l=nb[k];if(!l.length)return v;const a=[0,0,0];for(const q of l)for(let e=0;e<3;e++)a[e]+=D[q][e]*.9/l.length;return a[0]**2+a[1]**2+a[2]**2>v[0]**2+v[1]**2+v[2]**2?a:v});of.forEach((o,k)=>{for(const i of o){const p=TP.get(i);for(let e=0;e<3;e++)pos[i*3+e]=p[e]+D[k][e]}})}
'''+y)
open('drape_j.js','w').write(d)
# the arm that carries the slingshot swings freely forward; its backswing ends softly in front of the bag. A pure limit on the angle, no spring, so no lag and no overshoot
s=open('jopay.js').read()
def J(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
J("this.st=this.st||{l:[0,0,0,0,0,0]","""{const a=X.upperarm_l,A=P[a].slice(),d=sub(P[X.hand_l],A),fd=d[0]*Math.sin(yw)-d[1]*Math.cos(yw),an=Math.atan2(fd,-d[2])/D2,free=this.sh?sm(cl((1-this.sh.wl)*BS.sf,0,1)):1,mv_=sm(cl(Math.hypot(this.skirt.pv[0],this.skirt.pv[1])/120,0,1)),lo=sm(cl((-d[2]/len(d)+.1)/.4,0,1)),x=(BS.sm-an)/BS.sk,up=(x>30?x:Math.log(1+Math.exp(x)))*BS.sk*free*mv_*lo;this.aw=up;
      if(up>.05){const Q=rot([-Math.cos(yw),-Math.sin(yw),0],up);for(let i=a;i<P.length;i++){if(!this.sub(i,a))continue;R[i]=mm(Q,R[i]);P[i]=add(A,mv(Q,sub(P[i],A)))}}}
    this.st=this.st||{l:[0,0,0,0,0,0]""")
# where the shirt folds inward between two points of the skin, the skin under the fold goes in too: every shirt point is tested against the triangles of skin that lie under it at rest
R("this.tuck();this.layhair()","this.tuck();this.under2();this.tuck();this.layhair()")
R("  layhair(){","""  under2(){const{pos,nor,V,D,T}=this;let U=this.U2;if(!U){U=this.U2={t:[],p:[],g:[],w:[],M:null};const tw=new Map(this.TU.map(e=>[e[0],e[2]])),id=new Map,gi=i=>{const k=[0,1,2].map(c=>Math.round(V[i*3+c]*50)).join();let g=id.get(k);if(g===undefined){g=U.g.length;id.set(k,g);U.g.push([]);U.w.push(1)}return g},of=new Map;for(const i of tw.keys()){const g=gi(i);U.g[g].push(i);U.w[g]=Math.min(U.w[g],tw.get(i));of.set(i,g)}
      const tr=[];for(let t=0;t<T.length;t+=3){const e=[T[t],T[t+1],T[t+2]];if(e.every(i=>of.has(i)&&V[i*3+2]>112))tr.push([...e.map(i=>of.get(i)),...[0,1,2].map(c=>(V[e[0]*3+c]+V[e[1]*3+c]+V[e[2]*3+c])/3)])}
      const seen=new Set;for(let i=0;i<this.n;i++){if(D.part[i]!='tank'||V[i*3+2]<113)continue;const k=[0,1,2].map(c=>Math.round(V[i*3+c]*50)).join();if(seen.has(k))continue;seen.add(k);const r=tr.map((t,n)=>[(t[3]-V[i*3])**2+(t[4]-V[i*3+1])**2+(t[5]-V[i*3+2])**2,n]).sort((a,b)=>a[0]-b[0]).slice(0,22).filter(a=>a[0]<64);if(r.length)U.p.push([i,r.map(a=>a[1])])}U.t=tr;U.M=new Float32Array(U.g.length*3)}
    const M=U.M;for(let it=0;it<3;it++){M.fill(0);let any=0;for(const[i,l]of U.p){const x=pos[i*3],y=pos[i*3+1],z=pos[i*3+2];for(const n of l){const t=U.t[n],a=U.g[t[0]][0]*3,b=U.g[t[1]][0]*3,c=U.g[t[2]][0]*3,ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2],nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz_=ux*vy-uy*vx,A=nx*nx+ny*ny+nz_*nz_;if(A<1e-6)continue;const sx=x-pos[a],sy=y-pos[a+1],sz=z-pos[a+2],r=Math.sqrt(A),h=(sx*nx+sy*ny+sz*nz_)/r;if(h>BS.u2||h<-1.4||nx*nor[i*3]+ny*nor[i*3+1]+nz_*nor[i*3+2]<.45*r)continue;
        const g=((sy*vz-sz*vy)*nx+(sz*vx-sx*vz)*ny+(sx*vy-sy*vx)*nz_)/A,q=((uy*sz-uz*sy)*nx+(uz*sx-ux*sz)*ny+(ux*sy-uy*sx)*nz_)/A;if(g<-.1||q<-.1||g+q>1.1)continue;const f=BS.u2-h;any=1;for(let e=0;e<3;e++){const m=t[e],o=m*3;if(f>Math.hypot(M[o],M[o+1],M[o+2])){M[o]=-nx/r*f;M[o+1]=-ny/r*f;M[o+2]=-nz_/r*f}}}}
      if(!any)break;for(let m=0;m<U.g.length;m++){const w=U.w[m];if(M[m*3]||M[m*3+1]||M[m*3+2])for(const i of U.g[m])for(let c=0;c<3;c++)pos[i*3+c]+=M[m*3+c]*w}}}
  layhair(){""")
# the older push on single hair points chose a side of the shoulder for every point and flipped; the hair is laid by layhair() alone. drape() only builds the net of the hair
R("this.G2=new Float32Array(n*3)}","this.G2=new Float32Array(n*3)}return;")
open('jopay.js','w').write(s)
# the arm on the bag side makes room faster after a shot
s=open('jopay.js').read()
J("Z[k+1]+=((Z[k+2]-Z[k])*T.aw*T.aw-Z[k+1]*2*T.aw)*dt","const a_=q=='l'?BS.la:T.aw;Z[k+1]+=((Z[k+2]-Z[k])*a_*a_-Z[k+1]*2*a_)*dt")
open('jopay.js','w').write(s)

# right after a shot the arm comes down over the bag faster than the springs make room: what is still in the wool goes forward at the shoulder, only as far as needed. Runs after the bag has given way
s=open('jopay.js').read()
J("this.arms(dt);this.yield_(dt);","this.arms(dt);this.yield_(dt);this.clear(dt);")
J("  stiff(Q){" if "  stiff(Q){" in s else "  yield_(dt){","""  clear(dt){const X=this.ix,{P,R}=this,A=P[X.upperarm_l].slice(),Rp=R[X.pelvis],yw=Math.atan2(Rp[3],Rp[0]),W=this.tp.l.map(([b,o])=>sub(add(P[X[b]],mv(R[X[b]],o)),A)),fx=[-Math.cos(yw),-Math.sin(yw),0],in_=g=>{const Q=rot(fx,g);let m=9;for(const w of W)m=Math.min(m,this.offBag(add(A,mv(Q,w))));return m<BS.cg};
    let g=0;if(in_(0)){let a=0,b=0;while(b<BS.cm&&in_(b))b+=3;a=Math.max(b-3,0);for(let i=0;i<5;i++){const m=(a+b)/2;in_(m)?a=m:b=m}g=b}this.cg=Math.max(g,(this.cg||0)*Math.exp(-dt*BS.cr)-.05);if(this.cg<.05)return;const Q=rot(fx,this.cg);for(let i=X.upperarm_l;i<P.length;i++)if(this.sub(i,X.upperarm_l)){R[i]=mm(Q,R[i]);P[i]=add(A,mv(Q,sub(P[i],A)))}}
  yield_(dt){""")
# a pocket is one piece of cloth: small waves of the pants under it are taken out of the way it moved, its own shape stays
J("    for(const[i,g]of Q.u)for(let c=0;c<3;c++)pos[i*3+c]-=nor[i*3+c]*g;","""    if(!Q.e){const nb=Array.from({length:Q.n},()=>new Set);for(let e=0;e<Q.T.length;e+=3)for(let a=0;a<3;a++)for(let b=0;b<3;b++)if(a!=b)nb[Q.g[Q.T[e+a]]].add(Q.g[Q.T[e+b]]);Q.e=nb.map(s=>[...s])}
    {let d=new Float64Array(Q.n*3);Q.v.forEach((i,k)=>{const g=Q.g[k];for(let c=0;c<3;c++)d[g*3+c]=pos[i*3+c]-V[i*3+c]});const s0=d;for(let r=0;r<BS.pw;r++){const o=new Float64Array(d.length);for(let g=0;g<Q.n;g++){const l=Q.e[g];for(let c=0;c<3;c++){let s=0;for(const j of l)s+=d[j*3+c];o[g*3+c]=l.length?.5*d[g*3+c]+.5*s/l.length:d[g*3+c]}}d=o}Q.v.forEach((i,k)=>{const g=Q.g[k],t=Q.t[k],b=Q.b[k],n=[0,0,0],m=[0,0,0];for(let e=0;e<3;e++)for(let c=0;c<3;c++)n[c]+=nor[t[e]*3+c]*b[e];const l=len(n)||1;let h=0;for(let c=0;c<3;c++){m[c]=d[g*3+c]-s0[g*3+c];h+=m[c]*n[c]/l}h=Math.min(h,0);for(let c=0;c<3;c++)pos[i*3+c]+=m[c]-n[c]/l*h})}
    for(const[i,g]of Q.u)for(let c=0;c<3;c++)pos[i*3+c]-=nor[i*3+c]*g;""")
# the back pocket rides on the cloth exactly as on Inggo. stiff() stays in the file but is not called
J("    for(const[i,g]of Q.u)for(let c=0;c<3;c++)pos[i*3+c]-=nor[i*3+c]*g;","""    for(const[i,g]of Q.u)for(let c=0;c<3;c++)pos[i*3+c]-=nor[i*3+c]*g;""")
J("  // the pants under the shirt never look out through it","""  stiff(Q){const{pos,nor,V,T}=this,D=this.D,NX=9,NZ=20,ZT=BS.pz;if(!Q.st){const own=this.DP&&this.DP.own||[],TT=this.DP&&this.DP.T||T;Q.st=[];for(const s of[1,-1]){const k=[];let x0=1e9,x1=-1e9,z0=1e9;Q.v.forEach((i,n)=>{const x=V[i*3];if(x*s>0){k.push(n);x0=Math.min(x0,x);x1=Math.max(x1,x);z0=Math.min(z0,V[i*3+2])}});x0-=.2;x1+=.2;z0-=.2;const g=[],S=[];
        for(let e=0;e<TT.length;e+=3){const a=TT[e];if((D.part[a]=='shorts'||own[a]===0)&&V[a*3+1]>0&&V[a*3+2]>62&&V[a*3+2]<90&&V[a*3]*s>-3)S.push([a,TT[e+1],TT[e+2]])}
        for(let u=0;u<NZ;u++)for(let v=0;v<NX;v++){const x=x0+(x1-x0)*v/(NX-1),z=z0+(ZT-z0)*u/(NZ-1);let B=1e9,b=0;for(const t of S){const ax=V[t[0]*3],az=V[t[0]*3+2],ux=V[t[1]*3]-ax,uz=V[t[1]*3+2]-az,vx=V[t[2]*3]-ax,vz=V[t[2]*3+2]-az,d=ux*vz-uz*vx;if(Math.abs(d)<1e-6)continue;let q=((x-ax)*vz-(z-az)*vx)/d,h=((z-az)*ux-(x-ax)*uz)/d;const o=Math.max(0,-q,-h,q+h-1);if(o>.6)continue;const y=V[t[0]*3+1]*(1-q-h)+V[t[1]*3+1]*q+V[t[2]*3+1]*h,e=o*50-y;if(e<B){B=e;b=[t,1-q-h,q,h]}}g.push(b)}
        const rl=new Float64Array(NZ);for(let u=NZ-2;u>=0;u--){let l=0;for(let v=2;v<NX-2;v++){const p=n=>{const b=g[n];return[0,1,2].map(c=>V[b[0][0]*3+c]*b[1]+V[b[0][1]*3+c]*b[2]+V[b[0][2]*3+c]*b[3])},a=p(u*NX+v),b=p((u+1)*NX+v);l+=Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])}rl[u]=rl[u+1]+l/(NX-4)}
        Q.st.push({s,k,x0,x1,z0,g,rl,ok:g.every(b=>b)})}}
    this.sw=[];for(const o of Q.st){if(!o.ok)continue;const n=NX*NZ,G=new Float64Array(n*3),M=new Float64Array(n*3);for(let i=0;i<n;i++){const[t,a,b,d]=o.g[i];for(let c=0;c<3;c++){G[i*3+c]=pos[t[0]*3+c]*a+pos[t[1]*3+c]*b+pos[t[2]*3+c]*d;M[i*3+c]=nor[t[0]*3+c]*a+nor[t[1]*3+c]*b+nor[t[2]*3+c]*d}}
      const L=new Float64Array(NZ);for(let u=NZ-2;u>=0;u--){let l=0;for(let v=2;v<NX-2;v++){const a=(u*NX+v)*3,b=a+NX*3;l+=Math.hypot(G[a]-G[b],G[a+1]-G[b+1],G[a+2]-G[b+2])}L[u]=L[u+1]+l/(NX-4)}
      const st=L[0]/o.rl[0],w=sm(cl((st-1.12)/.3,0,1));this.sw.push([o.s,st,w]);if(w<.01)continue;const r=1+Math.min(st-1,BS.pr);
      // folds under the pocket are bridged, it never goes below the pants
      let A=G.slice();for(let q=0;q<4;q++){const E=A.slice();for(let u=0;u<NZ;u++)for(let v=0;v<NX;v++){let c0=0,x=0,y=0,z=0;for(const[a,b]of[[0,1],[0,-1],[1,0],[-1,0]]){const U=u+a,W=v+b;if(U<0||W<0||U>=NZ||W>=NX)continue;const j=(U*NX+W)*3;x+=E[j];y+=E[j+1];z+=E[j+2];c0++}if(c0<4)continue;const j=(u*NX+v)*3;A[j]=.5*E[j]+.5*x/4;A[j+1]=.5*E[j+1]+.5*y/4;A[j+2]=.5*E[j+2]+.5*z/4}}
      for(let i=0;i<n;i++){const j=i*3,l=Math.hypot(M[j],M[j+1],M[j+2])||1,d=((G[j]-A[j])*M[j]+(G[j+1]-A[j+1])*M[j+1]+(G[j+2]-A[j+2])*M[j+2])/l;if(d>0)for(let c=0;c<3;c++)A[j+c]+=M[j+c]/l*d}
      const at=z=>{const f=cl((z-o.z0)/(ZT-o.z0),0,1)*(NZ-1),u=Math.min(Math.floor(f),NZ-2),h=(o.rl[u]*(1-f+u)+o.rl[u+1]*(f-u))*r;let e=NZ-2;while(e>0&&L[e]<h)e--;return cl(e+(L[e]-h)/Math.max(L[e]-L[e+1],1e-6),0,NZ-1.001)};
      const zu=o.zu=new Map;for(const k of o.k){const i=Q.v[k]*3,f=at(V[i+2]),u=Math.floor(f),a=f-u,X=cl((V[i]-o.x0)/(o.x1-o.x0),0,1)*(NX-1),v=Math.min(Math.floor(X),NX-2),b=X-v,j=(u*NX+v)*3,p=[0,0,0],m=[0,0,0];for(let c=0;c<3;c++){const S=F=>(F[j+c]*(1-b)+F[j+3+c]*b)*(1-a)+(F[j+NX*3+c]*(1-b)+F[j+NX*3+3+c]*b)*a;p[c]=S(A);m[c]=S(M)}const l=Math.hypot(...m)||1;for(let c=0;c<3;c++)pos[i+c]+=(p[c]+m[c]/l*(Q.h[k]+BS.pl)-pos[i+c])*w}}}
  // the pants under the shirt never look out through it""")
open('jopay.js','w').write(s)
