// ---- cloth of the waist: one smooth sheet of 40 columns under both skirts, one for the lower part of the shirt.
// The folds are not simulated: they sit on the sheet as height and give way when the sheet is stretched or lies on a leg, as real folds do. So nothing crumples and the two layers can never cross
const ST={wx:9.5,z:.55,g:900,ki:.72,kr:.7,air:.9,it:4,h:1/200,pad:1.0,up:1.02,lo:.86,hs:1.13,hl:.84,sm:.16,vmax:420,fl:.7,flat:.16,wsh:26,shp:1.0};
class Sheet{
  constructor(C,X0,W,o){this.C=C;this.R=X0.length/C;this.X0=X0;this.W=W;Object.assign(this,o);const n=this.n=X0.length;this.x=X0.map(p=>p.slice());this.v=X0.map(()=>[0,0,0]);this.g=X0.map(p=>p.slice());this.gp=null;const R=this.R,E=this.E=[],d=(a,b)=>len(sub(X0[a],X0[b]));
    for(let r=0;r<R;r++)for(let c=0;c<C;c++){const i=r*C+c,j=r*C+(c+1)%C;E.push([i,j,d(i,j),ST.hs,ST.hl,.45]);if(r+1<R){E.push([i,i+C,d(i,i+C),ST.up,ST.lo,1]);E.push([i,j+C,d(i,j+C),1.14,.84,.3]);E.push([j,i+C,d(j,i+C),1.14,.84,.3])}}
    this.o=X0.map(p=>nz([p[0],p[1]+.6,0]))}
  // where the bones would carry every point
  guide(H){for(let i=0;i<this.n;i++){const p=[0,0,0];for(const[b,w]of this.W[i]){const q=mv(H.R[b],sub(this.X0[i],H.D.H[b]));for(let e=0;e<3;e++)p[e]+=w*(H.P[b][e]+q[e])}this.g[i]=p}}
  // out of the legs. The way out is the outside of the leg on this side of the cloth, never through the leg
  hit(i,S){const p=this.x[i],n0=this.o[i];let hit=0;for(const s of S){const ab=s.d,ap=sub(p,s.a);let t=dot(ap,ab)/s.l2;if(t<0)t=0;else if(t>1)t=1;const c=[ap[0]-ab[0]*t,ap[1]-ab[1]*t,ap[2]-ab[2]*t],r=s.r0+(s.r1-s.r0)*t+this.pad,l=len(c);if(l>=r)continue;
      let o=mv(s.R,n0);if(s.up)o=add(mul(o,.55),mul(add(mv(this.Rp,n0),[0,0,.45]),1));o=sub(o,mul(s.u,dot(o,s.u)));const ol=len(o);if(ol<.05)continue;o=mul(o,1/ol);const f=l>1e-3?dot(c,o)/l:0;let q;
      if(f>.15)q=mul(c,(r-l)/l);else{const h=dot(c,o),w=Math.sqrt(Math.max(l*l-h*h,0)),k=Math.sqrt(Math.max(r*r-w*w,0))-h;q=mul(o,Math.min(k,2.2))}
      p[0]+=q[0];p[1]+=q[1];p[2]+=q[2];hit=1}return hit}
  step(H,dt,S0,S1,floor){const{C,R,n,x,v,X0}=this,Rp=H.R[H.ix.pelvis],Pp=H.P[H.ix.pelvis];this.guide(H);const g1=this.g.map(p=>p.slice());this.Rp=Rp;
    let jump=!this.gp||len(sub(Pp,this.pp))>60;if(jump){for(let i=0;i<n;i++){x[i]=g1[i].slice();v[i]=[0,0,0]}this.gp=g1;this.pp=Pp.slice();this.R0=Rp;this.S=S1;S0=S1;this.vp=[0,0,0]}
    const pv=mul(sub(Pp,this.pp),1/dt);this.vp=add(this.vp,mul(sub(pv,this.vp),1-Math.exp(-dt*12)));
    const m=jump?60:Math.max(1,Math.ceil(dt/ST.h)),h=jump?ST.h:dt/m,dR=mm(Rp,tr(this.R0)),wh=this.wx||ST.wx,k=wh*wh,c=2*ST.z*wh,up=[Rp[2],Rp[5],Rp[8]],G=[up[0]*ST.g,up[1]*ST.g,(up[2]-1)*ST.g],y=x.map(p=>p.slice());
    const ki=1-Math.pow(1-ST.ki,1/m*1),st=slerp(I,dR,ST.kr/m),tm=mul(sub(Pp,this.pp),ST.ki/m),air=mul(this.vp,-ST.air*(this.wind===undefined?1:this.wind));
    for(let q=1;q<=m;q++){const u=jump?1:q/m,Sq=S1.map((s,j)=>{const z=S0[j]||s,a=add(mul(z.a,1-u),mul(s.a,u)),b=add(mul(z.b,1-u),mul(s.b,u)),d=sub(b,a);return{a,b,d,l2:dot(d,d)||1,u:nz(d),r0:s.r0,r1:s.r1,R:s.R,up:s.up}});
      const pc=add(mul(this.pp,1-u),mul(Pp,u));
      for(let i=0;i<n;i++){const w=this.w0[i]*k,cc=2*ST.z*Math.sqrt(w)*1,p=x[i],a=v[i],gg=this.gp[i],g=g1[i];if(!jump){const e=mv(st,sub(p,pc));for(let e_=0;e_<3;e_++)p[e_]=pc[e_]+e[e_]+tm[e_]*1}y[i][0]=p[0];y[i][1]=p[1];y[i][2]=p[2];const dm=Math.exp(-cc*h);for(let e=0;e<3;e++){const t=gg[e]*(1-u)+g[e]*u;a[e]=(a[e]+((t-p[e])*w+(G[e]+air[e])*this.fr[i])*h)*dm;p[e]+=a[e]*h}}
      // neighbours move alike
      if(ST.sm){const D=this.D||(this.D=x.map(()=>[0,0,0]));for(let i=0;i<n;i++)for(let e=0;e<3;e++)D[i][e]=x[i][e]-(this.gp[i][e]*(1-u)+g1[i][e]*u);for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_,a=D[r*C+(c_+1)%C],b=D[r*C+(c_+C-1)%C],t=r?D[i-C]:D[i],f=r+1<R?D[i+C]:D[i];for(let e=0;e<3;e++)x[i][e]+=ST.sm*((a[e]+b[e]+t[e]+f[e])/4-D[i][e])}}
      for(let it=0;it<ST.it;it++){for(const[a,b,l,hi,lo,s]of this.E){const A=x[a],B=x[b],dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],L=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6,t=L>l*hi?l*hi:L<l*lo?l*lo:0;if(!t)continue;const f=(L-t)/L*s*.5;A[0]+=dx*f;A[1]+=dy*f;A[2]+=dz*f;B[0]-=dx*f;B[1]-=dy*f;B[2]-=dz*f}
        for(let i=0;i<n;i++){this.hit(i,Sq);const fl=floor+ST.fl;if(x[i][2]<fl){x[i][2]=fl}}}
      for(let i=0;i<n;i++)for(let e=0;e<3;e++){const q_=(x[i][e]-y[i][e])/h;v[i][e]=cl(q_,-ST.vmax,ST.vmax)*(jump?.9:1)}}
    this.gp=g1;this.pp=Pp.slice();this.R0=Rp;
    // how much is left of the folds: less where the sheet is stretched round, almost none where it lies on a leg
    const F=this.F||(this.F=new Float64Array(n).fill(1)),F1=new Float64Array(n);for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_,a=r*C+(c_+1)%C,b=r*C+(c_+C-1)%C,s=(len(sub(x[a],x[i]))+len(sub(x[b],x[i])))/(len(sub(X0[a],X0[i]))+len(sub(X0[b],X0[i])));let k_=Math.sqrt(cl(1-(s-1)/ST.flat,0,1.7)),d=99;for(const q of S1){const ap=sub(x[i],q.a);let t=cl(dot(ap,q.d)/q.l2,0,1);d=Math.min(d,len(sub(ap,mul(q.d,t)))-q.r0-(q.r1-q.r0)*t)}F1[i]=Math.min(k_,Math.max(.12,(d-.35)/1.5))}
    for(let q=0;q<2;q++){const o=F1.slice();for(let r=0;r<R;r++)for(let c_=0;c_<C;c_++){const i=r*C+c_;F1[i]=Math.min(o[i]*1.15,.4*o[i]+.2*(o[r*C+(c_+1)%C]+o[r*C+(c_+C-1)%C])+.1*(o[r?i-C:i]+o[r+1<R?i+C:i]))}}
    const kf=jump?1:1-Math.exp(-dt*22);for(let i=0;i<n;i++)F[i]+=(Math.min(F1[i],F1[i])-F[i])*(F1[i]<F[i]?1:kf)}
}
// smooth surface through the points of a sheet: weights of 16 points for a place (column u, row t), and for both directions
const cr=t=>[[-.5*t**3+t*t-.5*t,1.5*t**3-2.5*t*t+1,-1.5*t**3+2*t*t+.5*t,.5*t**3-.5*t*t],[-1.5*t*t+2*t-.5,4.5*t*t-5*t,-4.5*t*t+4*t+.5,1.5*t*t-t]];
const spot=(C,R,u,t)=>{u=((u%C)+C)%C;t=cl(t,0,R-1);const a=Math.floor(u),b=Math.min(Math.floor(t),R-2),[A,dA]=cr(u-a),[B,dB]=cr(t-b),I_=[],w=[],wu=[],wt=[];for(let r=0;r<4;r++){const q=b-1+r,row=q<0?[[0,2],[1,-1]]:q>=R?[[R-1,2],[R-2,-1]]:[[q,1]];for(let c=0;c<4;c++)for(const[z,f]of row){const i=z*C+(a-1+c+C)%C,k=I_.indexOf(i);if(k<0){I_.push(i);w.push(A[c]*B[r]*f);wu.push(dA[c]*B[r]*f);wt.push(A[c]*dB[r]*f)}else{w[k]+=A[c]*B[r]*f;wu[k]+=dA[c]*B[r]*f;wt[k]+=A[c]*dB[r]*f}}}return{i:I_,w,wu,wt}};
const evalAt=(s,X)=>{const p=[0,0,0],a=[0,0,0],b=[0,0,0];for(let k=0;k<s.i.length;k++){const q=X[s.i[k]];for(let e=0;e<3;e++){p[e]+=s.w[k]*q[e];a[e]+=s.wu[k]*q[e];b[e]+=s.wt[k]*q[e]}}const l=1/(len(a)||1);a[0]*=l;a[1]*=l;a[2]*=l;const n=nz(cross(b,a)),t=cross(n,a);return[p,a,n,t]};
