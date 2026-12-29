"""writes jopay.js: the cloth of shirt and shorts is the one of hero 3; new are hair, creature bag and strap"""
s=open('../fin/ing/inggo.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]);s=s.replace(a,b)
def cut(a,b,new=''):
    global s
    i=s.index(a);j=s.index(b,i+1);s=s[:i]+new+s[j:]
r("// Inggo on the motion code. Bones, hands, blink, brows and the slingshot come from the shared hero; the sando, the denim shorts and the two ribbons are his own","// Jopay on the motion code. Bones, hands, blink, brows and the slingshot come from the shared hero; T-shirt and shorts use the cloth of hero 3; the hair, the creature bag and its strap are new")
cut("// ribbons: steps","const JT=","""// the parts the body carries. Hair: heights of the levels under the crown (from the head bone), speed of the spring, brake, share of bounce, wind, largest way, way toward the head, gap over the shirt
const HT={lv:[0,9,18,27],w:[13,10.5,8.8],z:[.42,.36,.32],ac:[.0016,.0034,.0058],wd:[.0016,.0052,.0105],mx:[2.2,5.6,9.6],in:[.25,.7,1.1],gr:[.8,2.6,5.2],gap:1.15,wh:.16,nk:.7};
// Bag: place where it hangs, length, swing, brake, share of bounce and wind, largest angle, radius of the thigh, how fast it falls back
const BG={pv:[20.5,1.5,82],w:9.2,z:.30,ac:.0165,wd:.00042,mx:26,tw:.35,rt:9.6,dn:7,gap:.6,hz:1,r:[12.2,12,12.2]};
""")
r("class Inggo extends PH","class Jopay extends PH");r("{InggoHero:Inggo,InggoSet:JT,RibbonSet:RT}","{JopayHero:Jopay,JopaySet:JT,HairSet:HT,BagSet:BG}")
r("this.hair={reset:()=>{this.ho=this.bo=null}}","this.hair={reset:()=>{this.HG=this.bs=null}}")
r("reset:()=>{this.CL=null;this.pp=null}","reset:()=>{this.CL=null;this.pp=null;this.HG=this.bs=null}")
r("const JT={chin:4,","const JT={chin:0,");r("cg:.7,","cg:.42,");r("lo:.95,r:140","lo:.5,r:140")
r("this.bones(B,dt,gz);this.chin(dt);","this.bones(B,dt,gz);this.sway(dt);")
r("r<1004","r<D_NT",2);r("row[a]<1004&&row[b]<1004","row[a]<D_NT&&row[b]<D_NT");r("if(!T.lp){","if(!T.lp){const D_NT=this.D.nt;")
cut("    // the towel rides on the shirt","    C.G=A=>new")
cut("    for(const[i,k,w]of C.rope)","    // soft floor")
r("this.swing(dt)}\n","this.collar();this.seat();this.band(dt);this.lock(dt)}\n")
cut("  // the ribbons: two chains","  // how far head, ear and neck reach","")
cut("  // how far head, ear and neck reach","  // what a ribbon can touch","")
r("// what a ribbon can touch below the head","// what the hair can touch below the head")
r("z<124.5&&t.every(i=>V[i*3+1]>-6&&Math.abs(V[i*3])<8.5)","z<126&&t.every(i=>V[i*3+1]>-6&&Math.abs(V[i*3])<8.5)")
r("const cov=i=>{","const cov=i=>{",1)
cut("  around(r){","  // the way out of the body","  around(L){const X=this.pos,o=[1e9,1e9,1e9,-1e9,-1e9,-1e9];for(const x of L)for(let c=0;c<3;c++){o[c]=Math.min(o[c],x[c]-5);o[c+3]=Math.max(o[c+3],x[c]+5)}this.NT=this.BT.filter(t=>{for(let c=0;c<3;c++){const a=X[t[0]*3+c],b=X[t[1]*3+c],d=X[t[2]*3+c];if(Math.max(a,b,d)<o[c]||Math.min(a,b,d)>o[c+3])return false}return true})}\n")
i=s.index("  // while he aims, the drawn rubber");j=s.index("// nearest place on a triangle");
s=s[:i]+r"""  // the creature bag hangs from its strap at the left hip. It swings like a real weight, and the thigh lifts it, never goes through it
  sway(dt){const D=this.D,X=this.ix,H=D.H,R=this.R,P=this.P,V=BG.pv,by=b=>add(P[X[b]],mv(R[X[b]],sub(V,H[X[b]]))),p=add(mul(by('pelvis'),.55),mul(by('spine_03'),.45)),Rp=R[X.pelvis],yaw=Math.atan2(Rp[3],Rp[0]),c=Math.cos(yaw),n=Math.sin(yaw),Ry=[c,-n,0,n,c,0,0,0,1],up=[Rp[2],Rp[5],Rp[8]];
    let S=this.bs;if(!S||len(sub(p,S.p))>60)S=this.bs={p:p.slice(),v:[0,0,0],a:[0,0],q:[0,0],l:0,wm:4};
    const v=mul(sub(p,S.p),1/dt),acc=S.wm>0?[0,0,0]:mul(sub(v,S.v),1/dt).map(x=>cl(x,-4200,4200));S.wm=Math.max(0,S.wm-1);S.p=p.slice();S.v=v;const L=(m,w)=>[m[0]*w[0]+m[3]*w[1]+m[6]*w[2],m[1]*w[0]+m[4]*w[1]+m[7]*w[2]],al=L(Ry,acc),vl=L(Ry,v),ul=L(Ry,up);
    // way of the bottom of the bag to the side and to the front, as an angle
    const N=3,h=dt/N,tg=[-vl[0]*BG.wd*14+ul[0]*-BG.tw,-vl[1]*BG.wd*14-ul[1]*BG.tw];for(let i=0;i<N;i++)for(let k=0;k<2;k++){S.q[k]+=(-(S.a[k]-tg[k])*BG.w*BG.w-2*BG.z*BG.w*S.q[k]-al[k]*BG.ac)*h;S.a[k]+=S.q[k]*h;const m=BG.mx*D2;if(Math.abs(S.a[k])>m){S.a[k]=Math.sign(S.a[k])*m;S.q[k]*=-.2}}
    // behind it lies the hip: the bag never swings into it
    const ph=[.99,-.12],e=S.a[0]*ph[0]+S.a[1]*ph[1];if(e<0){S.a[0]-=e*ph[0];S.a[1]-=e*ph[1];const u=S.q[0]*ph[0]+S.q[1]*ph[1];if(u<0){S.q[0]-=u*ph[0]*1.25;S.q[1]-=u*ph[1]*1.25}}
    const turn=(a,b)=>{const g=Math.hypot(a,b);return g<1e-5?I:rod([-b/g,a/g,0],-g)},mk=(t,f)=>mm(Ry,mm(turn(S.a[0]+ph[0]*t,S.a[1]+ph[1]*t),f||I));
    // points on the back and the bottom of the bag against both thighs
    const I0=D.cb;if(!this.bq){const f=I0.fw,r=I0.rt;this.bq=[];for(const[x,y,z]of[[-9,-4,-7],[-3,-7,-7],[3,-8,-6],[-10,-1,-2],[-6,-7,-1],[0,-9,-1],[-5,-3,-10],[0,-4,-10.5],[4,-5,-9],[-9,3,-6],[-6,4,-9.5],[0,4,-10.5],[6,2,-9.5]])this.bq.push(sub([0,1,2].map(k=>I0.C[k]+r[k]*x+f[k]*y+(k==2?z:0)),V))}
    const th=['l','r'].map(q=>[P[X['thigh_'+q]],P[X['calf_'+q]]]),deep=t=>{const M=mk(t);let m=-9;for(const o of this.bq){const w=add(p,mv(M,o));for(const[a,b]of th){const d=sub(b,a),s_=cl(dot(sub(w,a),d)/dot(d,d),0,1),g=len(sub(w,add(a,mul(d,s_))));m=Math.max(m,BG.rt-1.2*s_-g)}}return m};
    if(this.b0===undefined){this.b0=0;}let t=0;const R0=.0;for(let k=0;k<14&&deep(t)>R0;k++)t+=5.5*D2;S.l=t>S.l?S.l+(t-S.l)*(1-Math.exp(-dt*34)):S.l+(t-S.l)*(1-Math.exp(-dt*BG.dn));
    const M=mk(S.l);for(const b of['bag_root','bag_01','bag_02']){const i=X[b];R[i]=M;P[i]=add(p,mv(M,sub(H[i],V)))}this.bm={M,p}}
  // the strap: a pulled band over the shirt. Every place of its middle line is tied to one triangle of the shirt, both ends go to the bag
  band(dt){const D=this.D,G=D.stp,T=this.CL.tank,n=G.C.length,{pos,nor}=this,V0=this.V0||this.V;let S=this.SB;
    if(!S){S=this.SB={b:[],v:[]};const tri=[],tr=T.tri;for(let q=0;q<tr.length;q+=3){const s=[0,1,2].map(k=>this.src[T.of[tr[q+k]]]-this.src[T.of[0]]);if(s.every(k=>k<D.nt))tri.push([tr[q],tr[q+1],tr[q+2]])}
      for(let i=0;i<n;i++){let B=null;for(const t of tri){const q=near3(G.C[i],T.p0,t[0]*3,t[1]*3,t[2]*3);if(!B||q[3]<B.q[3])B={q,t}}const d=Math.sqrt(B.q[3]),A=B.t.map(k=>[T.p0[k*3],T.p0[k*3+1],T.p0[k*3+2]]),nn=nz(cross(sub(A[1],A[0]),sub(A[2],A[0]))),e=sub(G.C[i],[B.q[0],B.q[1],B.q[2]]);S.b.push({t:B.t,w:[B.q[4],B.q[5],B.q[6]],h:Math.max(.42,Math.min(d,1.2)),s:dot(nn,G.u[i])<0?-1:1,f:1-sm(cl((d-1.2)/2,0,1))})}
      for(let i=0;i<this.n;i++)if(D.part[i]=='strap_b'){const k=this.src[i]-G.o,r=Math.floor(k/G.M),p=sub([V0[i*3],V0[i*3+1],V0[i*3+2]],G.C[r]),q=[this.N0[i*3],this.N0[i*3+1],this.N0[i*3+2]],t=cross(G.u[r],G.w[r]);S.v.push([i,r,dot(p,G.u[r]),dot(p,G.w[r]),dot(p,t),dot(q,G.u[r]),dot(q,G.w[r]),dot(q,t)])}
      // ends of the strap: how much of a place belongs to the bag
      S.e=G.C.map((_,i)=>Math.max(1-sm(cl(i/7,0,1)),sm(cl((i-n+13)/12,0,1))))}
    const x=T.x,bm=this.bm,V=BG.pv,C=[],U=[],face=(b)=>{const p=[0,0,0];const a=b.t.map(k=>[pos[T.of[k]*3],pos[T.of[k]*3+1],pos[T.of[k]*3+2]]);for(let k=0;k<3;k++)for(let c=0;c<3;c++)p[c]+=a[k][c]*b.w[k];let u=[0,0,0];for(let k=0;k<3;k++){const j=T.of[b.t[k]]*3;for(let c=0;c<3;c++)u[c]+=nor[j+c]*b.w[k]}return[p,nz(u)]},Fp=S.b.map(face);
    for(let i=0;i<n;i++){const[p,u]=Fp[i],a=add(p,mul(u,S.b[i].h)),g=add(bm.p,mv(bm.M,sub(G.C[i],V))),w=Math.max(S.e[i],1-S.b[i].f);C.push(add(mul(a,1-w),mul(g,w)));U.push(nz(add(mul(u,1-w*.7),mul(mv(bm.M,G.u[i]),w*.7))))}
    const fix=S.e.map(e=>e>.98);for(let it=0;it<16;it++){for(let i=1;i<n-1;i++)if(!fix[i])for(let c=0;c<3;c++)C[i][c]+=.5*((C[i-1][c]+C[i+1][c])/2-C[i][c]);for(let i=1;i<n-1;i++){const[p,u]=Fp[i],d=sub(C[i],p),h=dot(d,u);if(h<.42&&h>-6&&len(d)<9)C[i]=add(C[i],mul(u,.42-h))}}
    for(let k=0;k<3;k++)for(let i=1;i<n-1;i++)U[i]=nz(add(U[i],mul(add(U[i-1],U[i+1]),.5)));
    this.SC=C.map(c=>c.slice());const Q=this.SC;for(let i=0;i<n;i++){const t=nz(sub(Q[Math.min(i+1,n-1)],Q[Math.max(i-1,0)])),u=nz(sub(U[i],mul(t,dot(U[i],t))));let w=cross(t,u);C[i]=[C[i],u,w,cross(u,w)]}
    if(S.sg===undefined){const t=nz(sub(G.C[30],G.C[29]));S.sg=dot(cross(t,G.u[30]),G.w[30])<0?-1:1}
    for(const[i,r,a,b,c,na,nb,nc]of S.v){const[p,u,w]=C[r],g=S.sg,t=cross(u,mul(w,g));for(let k=0;k<3;k++){pos[i*3+k]=p[k]+u[k]*a+w[k]*g*b+t[k]*c;nor[i*3+k]=u[k]*na+w[k]*g*nb+t[k]*nc}}}
  // the hair: eight guides around the head, three levels each. Every lock takes the way of the guides beside it, so all layers move as one head of hair and never cross
  lock(dt){const D=this.D,X=this.ix,K=D.lk,hi=X.head,H=D.H[hi],R=this.R[hi],P=this.P[hi],{pos,nor}=this,V0=this.V0||this.V,NG=8,top=H[2]+13,cy=1.6;
    const pl=p=>{const d=top-p[2],a=((Math.atan2(p[0],-(p[1]-cy))/2/Math.PI+1)%1)*NG,g=Math.floor(a)%NG;let q=0;while(q<2&&d>HT.lv[q+1])q++;return[g,a-Math.floor(a),q,Math.max(0,cl((d-HT.lv[q])/(HT.lv[q+1]-HT.lv[q]),0,1.25)),sm(cl((Math.hypot(p[0],p[1]-cy)-5)/6,0,1))]};
    if(!this.HL){const o=K.o,by=s=>Uint8Array.from(typeof atob=='function'?[...atob(s)].map(c=>c.charCodeAt(0)):Buffer.from(s,'base64')),i4=K.b==1?by(K.i):new Uint16Array(by(K.i).buffer),w4=new Float32Array(by(K.w).buffer),n=K.n,at=new Int32Array(n*2),f=new Float32Array(n*3);for(let k=0;k<n;k++){const i=(o+k)*3,a=pl([V0[i],V0[i+1],V0[i+2]]);at[k*2]=a[0];at[k*2+1]=a[2];f[k*3]=a[1];f[k*3+1]=a[3]*a[4];f[k*3+2]=a[4]}this.HL={i4,w4,at,f,C:K.c.map(p=>({p,a:pl(p)}))};this.body()}
    const L=this.HL,at=p=>add(P,mv(R,sub(p,H)));let S=this.HG;const c0=at([0,cy,H[2]+4]);if(!S||len(sub(c0,S.c))>60)S=this.HG={c:c0.slice(),v:[0,0,0],a:[0,0,0],s:[0,0,0],wm:4,t:0,d:[...Array(NG)].map(()=>[0,1,2].map(()=>[0,0,0])),q:[...Array(NG)].map(()=>[0,1,2].map(()=>[0,0,0])),R:R.slice(),pu:null};
    const v=mul(sub(c0,S.c),1/dt),k1=1-Math.exp(-dt*26);S.t+=dt;if(S.wm>0){S.wm--;S.v=v;S.s=v.slice()}const ac=sub(v,S.v).map(x=>cl(x/dt,-3600,3600));for(let k=0;k<3;k++){S.a[k]+=(ac[k]-S.a[k])*k1;S.s[k]+=(v[k]-S.s[k])*(1-Math.exp(-dt*9))}S.v=v;S.c=c0;
    const dn=mv(R,[0,0,-1]),sp=Math.hypot(S.s[0],S.s[1]),hd=sub([0,0,-1],dn),Rd=S.R;S.R=R.slice();
    for(let g=0;g<NG;g++){const a=g/NG*2*Math.PI,ol=[Math.sin(a),-Math.cos(a),0],ow=mv(R,ol),f=1+.10*Math.sin(g*2.4+1),pt=add(H,[ol[0]*12,ol[1]*12,-4]),lag=mul(sub(mv(Rd,sub(pt,H)),mv(R,sub(pt,H))),1);
      for(let k=0;k<3;k++){const d=S.d[g][k],q=S.q[g][k],w=HT.w[k]*f,h=dt/2;const gust=1+HT.wh*Math.sin(S.t*8.3-k*.9+g*1.7)+.10*Math.sin(S.t*13.1+g*2.9);for(let c=0;c<3;c++)d[c]+=cl(lag[c],-3,3)*(k+1)*.28;
        for(let s=0;s<2;s++)for(let c=0;c<3;c++){const tg=hd[c]*HT.gr[k]-(c<2?S.s[c]*HT.wd[k]*gust:S.s[2]*HT.wd[k]*.75);q[c]+=(-(d[c]-tg)*w*w-2*HT.z[k]*w*q[c]-S.a[c]*HT.ac[k]*w*w*.35)*h;d[c]+=q[c]*h}
        // never into the head, never further than soft hair goes. The length stays: what goes sideways comes up a little
        const e=dot(d,ow)+HT.in[k];if(e<0)for(let c=0;c<3;c++){d[c]-=ow[c]*e;}const l=len(d),m=HT.mx[k];if(l>m*.6){const y=m*.6+m*.4*(1-Math.exp(-(l-m*.6)/(m*.4)));for(let c=0;c<3;c++)d[c]*=y/l}}}
    // the way of one place: from the two guides beside it and the levels above and below
    const D0=[0,0,0],lift=mv(R,[0,0,1]),way=(g,f,q,t,rr)=>{const g2=(g+1)%NG,o=[0,0,0];for(const[G,w]of[[g,1-f],[g2,f]]){const a=q?S.d[G][q-1]:D0,b=S.d[G][q];for(let c=0;c<3;c++)o[c]+=w*(a[c]*rr*(1-t)+b[c]*t)}return o};
    // the places near shirt and hand look for a way out. The way spreads to the neighbours and comes and goes softly
    const nC=L.C.length,J=L.C.map(({p,a})=>add(at(p),way(a[0],a[1],a[2],a[3]*a[4],a[4]))),E=J.map(()=>[0,0,0]);this.around(J.filter((_,i)=>L.C[i].p[2]<132));
    const all=this.NT,ce=all.map(t=>[0,1,2].map(c=>(pos[t[0]*3+c]+pos[t[1]*3+c]+pos[t[2]*3+c])/3));
    J.forEach((p,i)=>{let q=p;if(L.C[i].p[2]<132&&all.length){this.NT=all.filter((_,k)=>{const c=ce[k];return Math.abs(c[0]-p[0])<7&&Math.abs(c[1]-p[1])<7&&Math.abs(c[2]-p[2])<7});let dz=this.NT.length?this.push(q,0):0;if(dz&&len(dz)>.6){/* deep inside: the nearest skin can be the wrong side. Front hair comes out to the front, back hair to the back */const y_=L.C[i].p[1],Rc=this.R[X.spine_05],DR_=(y_<-6.5?[[0,-1,.35]]:y_>-3?[[0,1,.35]]:[[0,.3,1],[0,1,.35]]).map(v=>nz(mv(Rc,v)));this.NT=all.filter((_,k)=>{const c=ce[k];return Math.abs(c[0]-p[0])<13&&Math.abs(c[1]-p[1])<13&&Math.abs(c[2]-p[2])<13});ways:for(let s=1;s<13;s++)for(const dr of DR_){const q2=add(p,mul(dr,s)),z=this.push(q2,HT.gap);if(!z||len(z)<HT.gap+.3){q=q2;break ways}}}
      if(this.NT.length)for(let y=0;y<4;y++){const z=this.push(q,HT.gap);if(!z)break;q=add(q,z)}}const h=this.hand(q,R);if(h)q=add(q,h);E[i]=sub(q,p)});this.NT=all;
    let u=E;for(let it=0;it<3;it++)u=u.map((x,i)=>{const nb=K.nb[i],m=mul(x,.5);for(const j of nb)for(let c=0;c<3;c++)m[c]+=u[j][c]*.5/nb.length;return len(m)>len(x)?m:x});
    // the spread way may still end inside: the last bit of the way out counts in full
    u=u.map((x,i)=>{const p=add(J[i],x);if(!len(x)||!all.length)return x;this.NT=all.filter((_,k)=>{const c=ce[k];return Math.abs(c[0]-p[0])<5&&Math.abs(c[1]-p[1])<5&&Math.abs(c[2]-p[2])<5});const z=this.NT.length?this.push(p,HT.gap*.8):0;return z?add(x,z):x});this.NT=all;
    // a lock stays one smooth piece: what one place does more than its neighbours is evened out
    for(let it=0;it<5;it++)u=u.map((x,i)=>{const nb=K.nb[i];if(!nb.length)return x;const m=[0,0,0];let r=0;for(const j of nb){for(let c=0;c<3;c++)m[c]+=u[j][c]/nb.length}r=len(sub(x,m));const k=sm(cl((r-.7)/1.6,0,1))*.8;return add(mul(x,1-k),mul(m,k))});
    const b_=S.pu;S.pu=u=b_&&b_.length==nC?u.map((x,j)=>add(b_[j],mul(sub(x,b_[j]),1-Math.exp(-dt*(len(x)>len(b_[j])?45:14))))):u;
    const{i4,w4,at:A,f:F}=L,o0=K.o;for(let k=0;k<K.n;k++){const g=A[k*2],q=A[k*2+1],f=F[k*3],t=F[k*3+1],rr=F[k*3+2],g2=(g+1)%NG,a1=q?S.d[g][q-1]:D0,a2=q?S.d[g2][q-1]:D0,b1=S.d[g][q],b2=S.d[g2][q],y=(o0+k)*3,h=HT.lv[q+1]-HT.lv[q];let o0_=0,o1=0,o2=0,s=0;
      for(let c=0;c<3;c++){const a=a1[c]*(1-f)+a2[c]*f,b=b1[c]*(1-f)+b2[c]*f;let o=a*rr*(1-t)+b*t;s+=(b-a)*nor[y+c];for(let e=0;e<4;e++){const w=w4[k*4+e];if(w)o+=w*u[i4[k*4+e]][c]}if(c==0)o0_=o;else if(c==1)o1=o;else o2=o}
      s=s/h*rr;const n0=nor[y]+lift[0]*s,n1=nor[y+1]+lift[1]*s,n2=nor[y+2]+lift[2]*s,L_=Math.hypot(n0,n1,n2)||1;nor[y]=n0/L_;nor[y+1]=n1/L_;nor[y+2]=n2/L_;const down=(o0_*o0_+o1*o1)/40;pos[y]+=o0_;pos[y+1]+=o1;pos[y+2]+=o2+Math.min(down,3)*.6}}
  // the collar and the cloth beside it stay even: a point that leaves the shape of its neighbours goes back to it. The turned edge is laid in again last
  collar(){const D=this.D,T=this.CL.tank,{pos,nor}=this;if(!this.CO){const p=T.p0,row=T.of.map(i=>this.src[i]),f0=Math.min(...row),E=new Map,nb=new Map;for(let t=0;t<T.tri.length;t+=3)if([0,1,2].every(k=>row[T.tri[t+k]]-f0<D.nt))for(let k=0;k<3;k++){const a=T.tri[t+k],b=T.tri[t+(k+1)%3],e=Math.min(a,b)*65536+Math.max(a,b);E.set(e,(E.get(e)||0)+1)}
      const rim=new Set,ln=new Map,put=(m,a,b)=>(m.get(a)||m.set(a,[]).get(a)).push(b);for(const[e,c]of E){const a=Math.floor(e/65536),b=e%65536;put(nb,a,b);put(nb,b,a);if(c==1&&p[a*3+2]>110&&p[b*3+2]>110&&Math.abs(p[a*3])<18.6&&Math.abs(p[b*3])<18.6){rim.add(a);rim.add(b);put(ln,a,b);put(ln,b,a)}}
      const I=[],W=[],NB=[];for(const a of nb.keys()){let d=99;for(const r of rim)d=Math.min(d,Math.hypot(p[a*3]-p[r*3],p[a*3+1]-p[r*3+1],p[a*3+2]-p[r*3+2]));const w=1-sm(cl((d-3)/3,0,1));if(w<.02)continue;const l=rim.has(a)?ln.get(a):nb.get(a);if(l.length<2)continue;I.push(a);W.push(w);NB.push(l)}
      const at=new Map(I.map((a,i)=>[a,i])),r=I.map((a,i)=>{const l=NB[i];return[0,1,2].map(k=>p[a*3+k]-l.reduce((s,b)=>s+p[b*3+k],0)/l.length)}),V=this.V0||this.V,q=[];D.part.forEach((n,i)=>{if(n!='tank')return;let b=1e9,k=-1;for(let j=0;j<T.n;j++){const e=(p[j*3]-V[i*3])**2+(p[j*3+1]-V[i*3+1])**2+(p[j*3+2]-V[i*3+2])**2;if(e<b){b=e;k=j}}if(b<1e-3)q.push([i,k])});this.edge(T);this.CO={I,W,NB,r,at,q:q.filter(a=>at.has(a[1])),li:q.map(([i,k])=>[i,T.lp.find(l=>l[0]==k)]).filter(a=>a[1]&&at.has(a[1][1]))}}
    const{I,W,NB,r,at,q,li}=this.CO,R=this.R[this.ix.spine_05],n=I.length,g=a=>[0,1,2].map(k=>pos[T.of[a]*3+k]),X0=I.map(g),rr=r.map(v=>mv(R,v)),nb_=NB.map(l=>l.map(a=>at.has(a)?at.get(a):-1)),fx=NB.map(l=>l.map(a=>at.has(a)?null:g(a)));let X=X0;
    for(let it=0;it<12;it++)X=X.map((x,i)=>{const l=nb_[i],t=[0,0,0];for(let j=0;j<l.length;j++){const y=l[j]<0?fx[i][j]:X[l[j]];t[0]+=y[0];t[1]+=y[1];t[2]+=y[2]}const d=[0,1,2].map(k=>t[k]/l.length+rr[i][k]-x[k]),w=.75*W[i]*sm(cl((len(d)-.06)/.25,0,1));return add(x,mul(d,w))});
    for(const[i,k]of q){const a=at.get(k);for(let c=0;c<3;c++)pos[i*3+c]=X[a][c]}
    for(const[i,[,k,u,a,b]]of li){const o=T.of[k]*3,y=T.of[u]*3,N=nz([nor[o],nor[o+1],nor[o+2]]),v=[pos[y]-pos[o],pos[y+1]-pos[o+1],pos[y+2]-pos[o+2]],w=nz(sub(v,mul(N,dot(v,N))));for(let c=0;c<3;c++)pos[i*3+c]=pos[o+c]+N[c]*Math.min(a,-.1)+w[c]*b}}
  // the turned edge of the shirt always lies behind the cloth it belongs to
  seat(){const D=this.D,{pos,nor}=this,V=this.V0||this.V;if(!this.ST){const I=[],b0=Math.min(...D.part.map((p,i)=>p=='tank'&&this.src[i]>=0?this.src[i]:1e9)),o=[];for(let i=0;i<D.part.length;i++)if(D.part[i]=='tank'){const s=this.src[i];if(s<0)continue;if(s-b0<D.nt)o.push(i);else I.push(i)}
      this.ST=I.map(i=>[i,o.map(k=>[(V[k*3]-V[i*3])**2+(V[k*3+1]-V[i*3+1])**2+(V[k*3+2]-V[i*3+2])**2,k]).sort((a,b)=>a[0]-b[0]).slice(0,5).map(e=>e[1])])}
    for(const[i,l]of this.ST){const j=i*3;for(const k of l){const o=k*3,d=(pos[j]-pos[o])*nor[o]+(pos[j+1]-pos[o+1])*nor[o+1]+(pos[j+2]-pos[o+2])*nor[o+2]+.24;if(d>0&&d<3)for(let c=0;c<3;c++)pos[j+c]-=nor[o+c]*d}}}
  // while Jopay aims, hand and rubber are beside the cheek: the hair there gives way to the back
  hand(p,R){const S=this.sh;if(!S||!(S.wl>.05||S.att>.05))return 0;const X=this.ix,Q=n=>this.P[X[n+'_r']],C=[[Q('hand'),Q('middle_01'),3.6],[Q('index_01'),Q('index_03'),2.0],[Q('middle_01'),Q('middle_03'),2.0],[Q('lowerarm'),Q('hand'),4.2],[Q('thumb_01'),Q('thumb_03'),1.8]];let o=null;for(const[a,b,r]of C){const d=sub(b,a),t=cl(dot(sub(p,a),d)/(dot(d,d)||1e-6),0,1),v=sub(p,add(a,mul(d,t))),l=len(v);if(l<r+1.2){const bk=mv(R,[-.45,.9,0]),u=nz(add(mul(v,1/(l||1)),mul(bk,1.4)));const m=mul(u,(r+1.2-l)*1.15);if(!o||len(m)>len(o))o=m}}return o||0}
}
"""+s[j:]
r("this.skirt.a[7][0]=Math.max(0,a-35)*.8}","this.skirt.a[7][0]=Math.max(0,a-35)*.8;this.wide()}\n"+'''  // the left arm keeps clear of the creature bag: the outline that the arms avoid goes around it
  wide(){const B=this.bm;if(!B)return;const I0=this.D.cb,V=BG.pv,S=this.skirt.P,c=add(B.p,mv(B.M,sub([I0.C[0],I0.C[1],I0.C[2]+BG.hz],V))),ax=[I0.rt,I0.fw,[0,0,1]].map(a=>mv(B.M,a)),m=this.P[this.ix.pelvis],up=mv(this.R[this.ix.pelvis],[0,0,1]);
    for(const k of[1,2,3])for(let j=0;j<5;j++){const p=S[k][j],t=dot(sub(p,m),up),o=add(m,mul(up,t)),d=nz(sub(p,o)),q=ax.map(a=>dot(sub(o,c),a)),e=ax.map(a=>dot(d,a));let A=0,b=0,C=-1;for(let i=0;i<3;i++){A+=(e[i]/BG.r[i])**2;b+=q[i]*e[i]/BG.r[i]**2;C+=(q[i]/BG.r[i])**2}const D_=b*b-A*C;if(D_<=0)continue;const s=(-b+Math.sqrt(D_))/A;if(s>dot(sub(p,o),d))S[k][j]=add(o,mul(d,s))}}''')
open('jopay.js','w').write(s)
