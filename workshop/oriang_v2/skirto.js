// ---- cloth of the waist: one smooth sheet of 40 columns under both skirts, one for the lower part of the shirt.
// The folds are not simulated: they sit on the sheet as height and give way when the sheet is stretched or lies on a leg, as real folds do. So nothing crumples and the two layers can never cross
const ST={wx:9.5,z:.55,g:900,ki:.72,kz:.93,lift:.30,kr:.7,air:.9,it:4,h:1/200,pad:1.0,up:1.02,lo:.86,hs:1.13,hl:.9,sm:.26,vmax:420,sh:38,st:300,fl:.7,flat:.30,far:.22,wsh:26,shp:1.0};
class Sheet{
  constructor(C,X0,W,o){this.C=C;this.R=X0.length/C;this.X0=X0;this.W=W;Object.assign(this,o);const n=this.n=X0.length;this.x=X0.map(p=>p.slice());this.v=X0.map(()=>[0,0,0]);this.g=X0.map(p=>p.slice());this.gp=null;const R=this.R,E=this.E=[],d=(a,b)=>len(sub(X0[a],X0[b]));
    for(let r=0;r<R;r++)for(let c=0;c<C;c++){const i=r*C+c,j=r*C+(c+1)%C;E.push([i,j,d(i,j),ST.hs,ST.hl,.45]);if(r+1<R){E.push([i,i+C,d(i,i+C),ST.up,ST.lo,1]);E.push([i,j+C,d(i,j+C),1.14,.84,.3]);E.push([j,i+C,d(j,i+C),1.14,.84,.3])}}
    this.o=X0.map(p=>nz([p[0],p[1]+.6,0]));this.hu=new Uint8Array(n);this.dr=X0.map(p=>X0[0][2]-p[2])}
  // where the bones would carry every point
  guide(H){for(let i=0;i<this.n;i++){const p=[0,0,0];for(const[b,w]of this.W[i]){const q=mv(H.R[b],sub(this.X0[i],H.D.H[b]));for(let e=0;e<3;e++)p[e]+=w*(H.P[b][e]+q[e])}this.g[i]=p}}
  // standing straight nothing pushes: beside a solid that is near at rest the free space is smaller
  room(S){this.pd=this.X0.map(p=>S.map(s=>{const ap=sub(p,s.a),t=cl(dot(ap,s.d)/s.l2,0,1);return Math.min(this.pad,len(sub(ap,mul(s.d,t)))-s.r0-(s.r1-s.r0)*t-.05)}))}
  // out of the legs. The way out is the outside of the leg on this side of the cloth, never through the leg
  hit(i,S){const p=this.x[i],n0=this.o[i],pd=this.pd[i];let hit=0;for(let z=0;z<S.length;z++){const s=S[z];const ab=s.d,ap=sub(p,s.a);let t=dot(ap,ab)/s.l2;if(t<0)t=0;else if(t>1)t=1;const c=[ap[0]-ab[0]*t,ap[1]-ab[1]*t,ap[2]-ab[2]*t],r=s.r0+(s.r1-s.r0)*t+pd[z],l=len(c);if(l>=r)continue;
      let o=mv(s.R,n0);if(s.up)o=add(mul(o,.55),mul(add(mv(this.Rp,n0),[0,0,.45]),1));o=sub(o,mul(s.u,dot(o,s.u)));const ol=len(o);if(ol<.05)continue;o=mul(o,1/ol);const f=l>1e-3?dot(c,o)/l:0;let q;
      let w=sm(cl((f+.15)/.8,0,1));if(s.up)w=Math.max(w,sm(cl((l-1.5)/3,0,1)));const e=nz(add(mul(c,l>1e-3?w/l:0),mul(o,1.0001-w))),h=dot(c,e);q=mul(e,Math.min(Math.sqrt(Math.max(h*h+r*r-l*l,0))-h,this.cp||1.6));
      p[0]+=q[0];p[1]+=q[1];p[2]+=q[2];hit=1}return hit}
  // the waist goes round the body: no point comes nearer to the axis of the hips than its place on the waistband, with some play further down. So a fast leg can never drive the skirt back through her
  belt(H,X,Rp,pc){const C=this.C;if(!this.bw){const h=H.D.H[H.ix.pelvis];this.bw=this.X0.map((p,i)=>{const r=Math.floor(i/C),q=sub(this.X0[i%C],h),o=this.o[i];return dot(q,o)-(r<2?.5:.5+(r-1)*.55)})}const Rt=tr(Rp);for(let i=0;i<this.n;i++){const o=mv(Rp,this.o[i]),b_=sub(X[i],pc),d=this.bw[i]-dot(b_,o);if(d>0){const q=mul(o,d);for(let e=0;e<3;e++)X[i][e]+=q[e]}}}
  // where every point would lie at rest in this pose: carried by the bones, then laid on the outside of the legs. The sheet may swing round this place but not get lost
  lay(H,g,S,Rp,Pp,floor){const C=this.C,R=this.R,n=this.n,x0=this.x,X=H.ix,D=H.D.H;
    // where a leg swings out, the cloth in front of it (or behind it) rides on that thigh, so the hem ends at the knee as it does standing
    const Tq=['l','r'].map(q=>({h:D[X['thigh_'+q]],p:H.P[X['thigh_'+q]],R:H.R[X['thigh_'+q]]})),ca=(z,v)=>add(z.p,mv(z.R,sub(v,z.h)));
    // past level the thigh goes up, not forward
    const up=[Rp[2],Rp[5],Rp[8]],hi=[S[0],S[4]].map(z=>sm(cl((dot(nz(sub(z.b,z.a)),up)+.35)/.3,0,1)));
    // how far each thigh is really lifted: standing, nothing changes
    const li=[S[0],S[4]].map(z=>sm(cl((dot(nz(sub(z.b,z.a)),up)+.48)/.24,0,1))),lm=Math.max(li[0],li[1]);this.fr=this.o.map(o=>lm*sm(cl((-o[1]+.25)/.45,0,1)));
    const rd=this.rd||(this.rd=new Float64Array(n));let q=g.map((p,i)=>{const v=this.X0[i],l=sm(cl((v[0]+4.5)/9,0,1)),t=add(mul(ca(Tq[0],v),l),mul(ca(Tq[1],v),1-l)),o=mv(Rp,this.o[i]),d=Math.max(dot(sub(t,p),o),this.o[i][1]<0?dot(sub(t,p),up)*(l*hi[0]+(1-l)*hi[1]):0),w=sm(cl((d+.5)/4,0,1))*sm(cl((this.dr[i]-1)/5,0,1))*sm(cl((-this.o[i][1]-.25)/.45,0,1))*(l*li[0]+(1-l)*li[1]);rd[i]=w;
      // it lies down on the thigh, it does not stand off it like a bell
      const y=add(p,mul(sub(t,p),w));if(w>.02)for(const[z,u]of[[S[0],l],[S[4],1-l]]){const a=sub(y,z.a),k=cl(dot(a,z.d)/z.l2,0,1.15),c=sub(a,mul(z.d,k)),L=len(c),m=z.r0+1.6;if(L>m){const f=(1-m/L)*w*u*.9;for(let e=0;e<3;e++)y[e]-=c[e]*f}}return y});
    this.x=q;this.cp=30;for(let t=0;t<4;t++){for(let i=0;i<n;i++)this.hit(i,S);this.belt(H,q,Rp,Pp);if(t<3){const b=q.map(p=>p.slice());for(let r=1;r<R;r++)for(let c=0;c<C;c++){const i=r*C+c,a=b[r*C+(c+1)%C],d=b[r*C+(c+C-1)%C];for(let e=0;e<3;e++)q[i][e]=b[i][e]*.5+(a[e]+d[e])*.25}}}
    // the back, and a standing figure, keep the plain guide
    for(let i=0;i<n;i++){const f=this.fr[i];if(f<1)q[i]=add(g[i],mul(sub(q[i],g[i]),f))}
    this.cp=0;this.x=x0;for(const p of q)if(p[2]<floor+ST.fl)p[2]=floor+ST.fl;return q}
  // no cloth of its own: it stays where the bones carry it and only gives way outward, softly spread over its neighbours. It can not fly off
  give(H,dt,S,floor,cap,top){const{C,R,n}=this,Rp=H.R[H.ix.pelvis];this.guide(H);const A=new Float64Array(n);for(let i=0;i<n;i++){const o=mv(Rp,this.o[i]),p=this.g[i];let m=0;for(let z=0;z<S.length;z++){const s=S[z],ap=sub(p,s.a),t=cl(dot(ap,s.d)/s.l2,0,1),c=sub(ap,mul(s.d,t)),r=s.r0+(s.r1-s.r0)*t+this.pd[i][z],l2=dot(c,c);if(l2>=r*r)continue;const h=dot(c,o),w=Math.max(l2-h*h,0);m=Math.max(m,Math.sqrt(Math.max(r*r-w,0))-h)}A[i]=cap*Math.tanh(m/cap)*this.gv[i]}
    for(let q=0;q<4;q++){const B=A.slice();for(let r=0;r<R;r++)for(let c=0;c<C;c++){const i=r*C+c,a=B[r*C+(c+1)%C],b=B[r*C+(c+C-1)%C],u=B[r?i-C:i],d=B[r+1<R?i+C:i];A[i]=Math.max(B[i]*(q<2?.94:.7),(a+b+u+d)/4*.98)}}
    const F=this.am||(this.am=A.slice()),k=1-Math.exp(-dt*14);for(let i=0;i<n;i++){F[i]=A[i]>F[i]?A[i]:F[i]+(A[i]-F[i])*k;this.x[i]=add(this.g[i],mul(mv(Rp,this.o[i]),F[i]));if(this.x[i][2]<floor+.8)this.x[i][2]=floor+.8}
    // the hem always covers the top of the skirt
    const up=[Rp[2],Rp[5],Rp[8]],L=new Float64Array(C);for(let c=0;c<C;c++)L[c]=Math.max(0,dot(sub(this.x[c],top[c]),up)+3.2);for(let q=0;q<3;q++){const B=L.slice();for(let c=0;c<C;c++)L[c]=Math.max(B[c],(B[(c+1)%C]+B[(c+C-1)%C])/2*.97)}for(let i=0;i<n;i++){const r=Math.floor(i/C),w=1-sm(r/(R-1));if(w>0)this.x[i]=sub(this.x[i],mul(up,L[i%C]*w))}
    // and lies outside of it
    const Pp=H.P[H.ix.pelvis],Rt=tr(Rp),q0=top.slice(0,5*C).map(p=>mv(Rt,sub(p,Pp))),O=new Float64Array(n),cy=.2-H.D.H[H.ix.pelvis][1];for(let i=0;i<n;i++){const q=mv(Rt,sub(this.x[i],Pp)),o=this.o[i];let m=0;for(let dc=-1;dc<2;dc++)for(let r=0;r<5;r++){const t=q0[r*C+(i%C+dc+C)%C],dz=q[2]-t[2];if(dz>4||dz<-4)continue;const e=((t[0]-q[0])*o[0]+(t[1]-q[1])*o[1])+1.9*sm(cl((4-Math.abs(dz))/2.5,0,1))-(dc?1.2:0);if(e>m)m=e}O[i]=Math.min(m,7)}
    for(let q=0;q<3;q++){const B=O.slice();for(let r=0;r<R;r++)for(let c=0;c<C;c++){const i=r*C+c;O[i]=Math.max(B[i]*(q?.9:1),(B[r*C+(c+1)%C]+B[r*C+(c+C-1)%C]+B[r?i-C:i]+B[r+1<R?i+C:i])/4)}}for(let i=0;i<n;i++)if(O[i]>0)this.x[i]=add(this.x[i],mul(mv(Rp,this.o[i]),O[i]*(1-sm(cl((Math.floor(i/C)-4)/3,0,1)))))}
  step(H,dt,S0,S1,floor){const{C,R,n,x,v,X0}=this,Rp=H.R[H.ix.pelvis],Pp=H.P[H.ix.pelvis];this.guide(H);const g1=this.g.map(p=>p.slice());this.Rp=Rp;const g2=this.lay(H,g1,S1,Rp,Pp,floor);
    let jump=!this.gp||len(sub(Pp,this.pp))>60;if(jump){for(let i=0;i<n;i++){x[i]=g1[i].slice();v[i]=[0,0,0]}this.gp=g1;this.g2=g2;this.pp=Pp.slice();this.R0=Rp;this.S=S1;S0=S1;this.vp=[0,0,0]}
    const pv=mul(sub(Pp,this.pp),1/dt);this.vp=add(this.vp,mul(sub(pv,this.vp),1-Math.exp(-dt*12)));
    const m=jump?60:Math.max(1,Math.ceil(dt/ST.h)),h=jump?ST.h:dt/m,dR=mm(Rp,tr(this.R0)),wh=this.wx||ST.wx,k=wh*wh,c=2*ST.z*wh,up=[Rp[2],Rp[5],Rp[8]],G=[up[0]*ST.g,up[1]*ST.g,(up[2]-1)*ST.g],y=x.map(p=>p.slice());
    const ki=1-Math.pow(1-ST.ki,1/m*1),st=slerp(I,dR,ST.kr/m),tm=mul(sub(Pp,this.pp),ST.ki/m),air=mul(this.vp,-ST.air*(this.wind===undefined?1:this.wind));
    for(let q=1;q<=m;q++){const u=jump?1:q/m,Sq=S1.map((s,j)=>{const z=S0[j]||s,a=add(mul(z.a,1-u),mul(s.a,u)),b=add(mul(z.b,1-u),mul(s.b,u)),d=sub(b,a);return{a,b,d,l2:dot(d,d)||1,u:nz(d),r0:s.r0,r1:s.r1,R:s.R,up:s.up}});
      const pc=add(mul(this.pp,1-u),mul(Pp,u));
      for(let i=0;i<n;i++){const w=this.w0[i]*k,cc=2*ST.z*Math.sqrt(w)*1,p=x[i],a=v[i],gg=this.gp[i],g=g1[i];if(!jump){const e=mv(st,sub(p,pc));for(let e_=0;e_<3;e_++)p[e_]=pc[e_]+e[e_]+tm[e_]*(e_==2?ST.kz/ST.ki:1)}y[i][0]=p[0];y[i][1]=p[1];y[i][2]=p[2];const dm=Math.exp(-cc*h);for(let e=0;e<3;e++){const t=gg[e]*(1-u)+g[e]*u;a[e]=(a[e]+((t-p[e])*w+(G[e]+(e==2?cl(air[e],-120,160):cl(air[e],-420,420)))*this.fr[i])*h)*dm;p[e]+=a[e]*h}
        // air lifts a skirt a little, it never turns it up. Only a leg may do that
        if(!this.hu[i]){const t=[0,1,2].map(e=>gg[e]*(1-u)+g[e]*u),d=dot(sub(p,t),up),m=.6+ST.lift*this.dr[i];if(d>m){const q=(d-m)*.6;for(let e=0;e<3;e++)p[e]-=up[e]*q;const vu=dot(a,up);if(vu>0)for(let e=0;e<3;e++)a[e]-=up[e]*vu}}}
      // neighbours move alike
      if(ST.sm){const D=this.D||(this.D=x.map(()=>[0,0,0]));for(let i=0;i<n;i++)for(let e=0;e<3;e++)D[i][e]=x[i][e]-(this.gp[i][e]*(1-u)+g1[i][e]*u);for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_,a=D[r*C+(c_+1)%C],b=D[r*C+(c_+C-1)%C],t=r?D[i-C]:D[i],f=r+1<R?D[i+C]:D[i];for(let e=0;e<3;e++)x[i][e]+=ST.sm*((a[e]+b[e]+t[e]+f[e])/4-D[i][e])}}
      for(let it=0;it<ST.it;it++){for(const[a,b,l,hi,lo,s]of this.E){const A=x[a],B=x[b],dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],L=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6,t=L>l*hi?l*hi:L<l*lo?l*lo:0;if(!t)continue;const f=(L-t)/L*s*.5;A[0]+=dx*f;A[1]+=dy*f;A[2]+=dz*f;B[0]-=dx*f;B[1]-=dy*f;B[2]-=dz*f}
        for(let i=0;i<n;i++){if(this.hit(i,Sq)&&it==0)this.hu[i]=9;else if(it==0&&this.hu[i])this.hu[i]--;const fl=floor+ST.fl;if(x[i][2]<fl){x[i][2]=fl}}
        this.belt(H,x,Rp,pc);
        // the waistband can go up over a raised leg, never down off the hips
        for(let i=0;i<2*C;i++){const u1=1-u,g=[0,1,2].map(e=>this.gp[i][e]*u1+g1[i][e]*u),d=dot(sub(x[i],g),up),lo=i<C?-.2:-1.4;if(d<lo)x[i]=add(x[i],mul(up,lo-d));else if(d>(i<C?2:3.5))x[i]=add(x[i],mul(up,(i<C?2:3.5)-d))}}
      for(let i=0;i<n;i++){const o=[0,1,2].map(e=>x[i][e]-this.g2[i][e]*(1-u)-g2[i][e]*u),l=len(o),D=(1.5+ST.far*this.dr[i])*(1-.75*this.rd[i])+30*(1-this.fr[i]);if(l>D){const f=D/l-1;for(let e=0;e<3;e++)x[i][e]+=o[e]*f}}
      for(let i=0;i<n;i++)for(let e=0;e<3;e++){const q_=(x[i][e]-y[i][e])/h;v[i][e]=cl(q_,-ST.vmax,ST.vmax)*(jump?.9:1)}}
    this.gp=g1;this.g2=g2;this.pp=Pp.slice();this.R0=Rp;
    // what is shown follows the sheet in the frame of the hips a moment later, so no point ever jumps from one picture to the next
    const Rt=tr(Rp),kk=jump?1:1-Math.exp(-dt*ST.sh),mx=ST.st*dt;if(!this.y||jump){this.y=x.map(p=>mv(Rt,sub(p,Pp)));this.vy=x.map(()=>[0,0,0])}const sx=this.sx||(this.sx=x.map(()=>[0,0,0]));for(let i=0;i<n;i++){const t=mv(Rt,sub(x[i],Pp)),y_=this.y[i],V=this.vy[i];if(jump){this.y[i]=t}else{const w=ST.sh,m=4,h_=dt/m;for(let q=0;q<m;q++)for(let e=0;e<3;e++){V[e]+=((t[e]-y_[e])*w*w-2*w*V[e])*h_;y_[e]+=V[e]*h_}}{const w=1-Math.min(Math.floor(i/C)/4,1);if(w>0)for(let e=0;e<3;e++)this.y[i][e]+=(t[e]-this.y[i][e])*w}sx[i]=add(Pp,mv(Rp,this.y[i]));if(sx[i][2]<floor+ST.fl)sx[i][2]=floor+ST.fl}
    if(!jump)for(let i=0;i<n;i++){const o=sub(sx[i],g2[i]),l=len(o),D=(2+ST.far*this.dr[i])*(1-.75*this.rd[i])+30*(1-this.fr[i]);if(l>D)sx[i]=add(g2[i],mul(o,D/l))}
    // the late sheet still gives way to the legs at once, neighbours share the push
    if(!jump){const x0=this.x,D=this.D||(this.D=x.map(()=>[0,0,0]));for(let q=0;q<3;q++){this.belt(H,sx,Rp,Pp);const b=sx.map(p=>p.slice());this.x=sx;this.cp=8;for(let z=0;z<3;z++)for(let i=0;i<n;i++)this.hit(i,S1);this.cp=0;this.x=x0;for(let i=0;i<n;i++)D[i]=sub(sx[i],b[i]);for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_,a=D[r*C+(c_+1)%C],e_=D[r*C+(c_+C-1)%C],t=D[r?i-C:i],f=D[r+1<R?i+C:i],m=[0,1,2].map(e=>(a[e]+e_[e]+t[e]+f[e])/4),d=D[i];if(dot(m,m)>dot(d,d))sx[i]=add(b[i],mul(m,.9))}}
      // where the late sheet is caught on a knee and pulled long between two points, it is taken to where the cloth really is
      const W=new Float64Array(n),ex=(a,b)=>{const l=len(sub(X0[a],X0[b])),q=len(sub(sx[a],sx[b]))/l,t=len(sub(x[a],x[b]))/l,m=Math.max(q/Math.max(t,1),Math.min(q<.7&&t>q?t/Math.max(q,.05)*.8:0,2)),w=sm(cl((m-1.1)/.35,0,1));if(w>W[a])W[a]=w;if(w>W[b])W[b]=w};for(let i=0;i<n;i++){ex(i,i-i%C+(i%C+1)%C);if(i+C<n)ex(i,i+C)}
      for(let q=0;q<5;q++){const B=W.slice();for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_,a=B[r*C+(c_+1)%C],b=B[r*C+(c_+C-1)%C],t=B[r?i-C:i],f=B[r+1<R?i+C:i];W[i]=Math.max(B[i],q<2?Math.max(a,b,t,f)*.92:(a+b+t+f)/4)}}
      const w0=this.cw||(this.cw=new Float64Array(n)),kw=Math.exp(-dt*9);for(let i=0;i<n;i++){const w=w0[i]=Math.max(W[i],w0[i]*kw);if(w>.002)for(let e=0;e<3;e++)sx[i][e]+=(x[i][e]-sx[i][e])*w}
      for(let i=0;i<n;i++)this.y[i]=mv(Rt,sub(sx[i],Pp))}
    // how much is left of the folds: less where the sheet is stretched round, almost none where it lies on a leg
    const F=this.F||(this.F=new Float64Array(n).fill(1)),F1=new Float64Array(n);for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_,a=r*C+(c_+1)%C,b=r*C+(c_+C-1)%C,s=(len(sub(x[a],x[i]))+len(sub(x[b],x[i])))/(len(sub(X0[a],X0[i]))+len(sub(X0[b],X0[i])));let k_=Math.sqrt(cl(1-(s-1)/ST.flat,0,1.7)),d=99;for(const q of S1){const ap=sub(x[i],q.a);let t=cl(dot(ap,q.d)/q.l2,0,1);d=Math.min(d,len(sub(ap,mul(q.d,t)))-q.r0-(q.r1-q.r0)*t)}F1[i]=Math.min(k_,Math.max(.30,(d-.2)/1.2))}
    for(let q=0;q<2;q++){const o=F1.slice();for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_;F1[i]=Math.min(o[i]*1.15,.4*o[i]+.2*(o[r*C+(c_+1)%C]+o[r*C+(c_+C-1)%C])+.1*(o[r?i-C:i]+o[r+1<R?i+C:i]))}}
    const kf=jump?1:1-Math.exp(-dt*22);for(let i=0;i<n;i++)F[i]+=(Math.min(F1[i],F1[i])-F[i])*(F1[i]<F[i]?1:kf)}
}
// smooth surface through the points of a sheet: weights of 16 points for a place (column u, row t), and for both directions
const cr=t=>[[-.5*t**3+t*t-.5*t,1.5*t**3-2.5*t*t+1,-1.5*t**3+2*t*t+.5*t,.5*t**3-.5*t*t],[-1.5*t*t+2*t-.5,4.5*t*t-5*t,-4.5*t*t+4*t+.5,1.5*t*t-t]];
const spot=(C,R,u,t)=>{u=((u%C)+C)%C;t=cl(t,0,R-1);const a=Math.floor(u),b=Math.min(Math.floor(t),R-2),[A,dA]=cr(u-a),[B,dB]=cr(t-b),I_=[],w=[],wu=[],wt=[];for(let r=0;r<4;r++){const q=b-1+r,row=q<0?[[0,2],[1,-1]]:q>=R?[[R-1,2],[R-2,-1]]:[[q,1]];for(let c=0;c<4;c++)for(const[z,f]of row){const i=z*C+(a-1+c+C)%C,k=I_.indexOf(i);if(k<0){I_.push(i);w.push(A[c]*B[r]*f);wu.push(dA[c]*B[r]*f);wt.push(A[c]*dB[r]*f)}else{w[k]+=A[c]*B[r]*f;wu[k]+=dA[c]*B[r]*f;wt[k]+=A[c]*dB[r]*f}}}return{i:I_,w,wu,wt}};
const evalAt=(s,X)=>{const p=[0,0,0],a=[0,0,0],b=[0,0,0];for(let k=0;k<s.i.length;k++){const q=X[s.i[k]];for(let e=0;e<3;e++){p[e]+=s.w[k]*q[e];a[e]+=s.wu[k]*q[e];b[e]+=s.wt[k]*q[e]}}const l=1/(len(a)||1);a[0]*=l;a[1]*=l;a[2]*=l;const n=nz(cross(b,a)),t=cross(n,a);return[p,a,n,t]};
