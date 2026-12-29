"""writes oriang.js. Shared: skirt solver, bones, hands, blink, slingshot (narda.js) and the hair guides (jopay.js). Own: order of the layers, bag"""
import re
J=open('__REPO__/workshop/jopay/work/jopay.js').read()
def meth(n):
    i=J.index('\n  '+n+'(')+1;j=i
    k=J.index('\n  ',i+3)
    while True:      # to the next method at two spaces
        m=re.match(r'  (//|[a-zA-Z_]\w*\()',J[k+1:k+40])
        if m:break
        k2=J.find('\n  ',k+3);e=J.find('\n}',k)
        if e!=-1 and (k2==-1 or e<k2):k=e;break
        k=k2
    return J[i:k]+'\n'
near3=J[J.index('function near3'):J.index('Object.assign(G,{JopayHero')]
rod=re.search(r'\nconst rod=.*',J).group(0)
s='''// Oriang on the motion code. Skirt solver, bones, hands, blink and slingshot come from the shared hero, the hair guides from hero 4. Her own: the order of the layers, and the bag behind the hip
(function(G){
const {I,add,sub,mul,mv,mm,tr,nz,len,cross,rot,sm,cl,D2,dot}=G.KidMath,PH=G.NardaHero,SKT=G.NardaSkirt;
const dec=(s,A)=>{const b=typeof atob=='function'?Uint8Array.from(atob(s),c=>c.charCodeAt(0)):new Uint8Array(Buffer.from(s,'base64'));return new A(b.buffer,b.byteOffset,b.byteLength/A.BYTES_PER_ELEMENT)};'''+rod+'''
Object.assign(SKT,{hem:0,drp:0});
// hair: heights of the levels under the crown, speed of the spring, brake, share of bounce, wind, largest way, way toward the head, gap over the shirt
const HT={lv:[0,9,18,27],w:[14,11.5,10],z:[.44,.40,.38],ac:[.0013,.0028,.0044],wd:[.0014,.0040,.0076],mx:[1.8,4.4,7.2],in:[.2,.55,.85],gr:[.6,2.0,3.8],gap:1.0,wh:.14,nk:.7};
// layers: how far the upper skirt lifts off the lower one, and how fast. Bag: swing, brake, bounce, wind, largest angle, how fast it falls back
const OL={fl:1.5,w:11,z:.42,wv:.35,hem:.55,b1:2,b2:14,gap:.5},BG={w:8.6,z:.30,ac:.0125,wd:.00034,mx:24,tw:.30,dn:7,r:[9.5,6.5,11]};
class Oriang extends PH{
  constructor(N){super(N);this.V=dec(N.v,Float32Array);this.hair={reset:()=>{this.HG=this.bs=this.fx=null;if(this.sim){this.sim.CLO=null}}}}
  // the simulated cloth is a light net of its own: outer side of the lower skirt, the shirt, and the feet. All other layers follow it, so no layer can pass another
  build(){const D=this.D,V0=this.V0||this.V,O=D.ori,at=[],part=[],src=[],id=new Map,first=new Map;for(let i=0;i<this.n;i++)if(this.src[i]>=0&&!first.has(this.src[i]))first.set(this.src[i],i);this.first=first;
    const put=(i,p)=>{id.set(this.src[i],at.length);at.push(i);part.push(p);src.push(at.length-1)};
    for(let k=0;k<O.nc*O.nr;k++)put(first.get(O.sk+k),'skirt');const a0=D.part.indexOf('tank'),s0=this.src[a0];let o=1e9;for(let i=0;i<this.n;i++)if(D.part[i]=='tank')o=Math.min(o,this.src[i]);this.so=o;for(let k=0;k<D.nt;k++)if(first.has(o+k))put(first.get(o+k),'shirt');
    for(let i=0;i<this.n;i++)if(D.part[i]=='leg'&&V0[i*3+2]<4&&!id.has(this.src[i]))put(i,'leg');
    const n=at.length,T=[],g3=(A,k)=>{const r=new Float32Array(n*k);at.forEach((i,j)=>{for(let c=0;c<k;c++)r[j*k+c]=A[i*k+c]});return r};for(let e=0;e<this.T.length;e+=3){const t=[0,1,2].map(c=>id.get(this.src[this.T[e+c]]));if(t.every(x=>x!==undefined)&&(this.T[e]<this.n)&&this.src[this.T[e]]>=0)T.push(...t)}
    const S=this.sim=Object.create(this);Object.assign(S,{D:{part,col:D.col,names:D.names,H:D.H,grp:[],pa:D.pa},n,V0:g3(V0,3),N0:g3(this.N0,3),wi:g3(this.wi,4),ww:g3(this.ww,4),pos:new Float32Array(n*3),nor:new Float32Array(n*3),src:Int32Array.from(src),T:Int32Array.from(T),TL:[],CLO:null});this.at=at;
    // places of every point of a part, with all their copies along the seams
    const cop=new Map;for(let i=0;i<this.n;i++){const s=this.src[i];if(s>=0){(cop.get(s)||cop.set(s,[]).get(s)).push(i)}}this.cop=cop;
    const P=i=>[V0[i*3],V0[i*3+1],V0[i*3+2]],sk=(r,c)=>r*O.nc+(c%O.nc),U=k=>{const j=at[k]*3;return[V0[j],V0[j+1],V0[j+2]]};
    // a layer is tied to the place of the skirt under it: cell of the net, share along and across, height over the cloth
    const nrm=(p,q,r,c)=>{const a=q(sk(r,c)),b=q(sk(r,c+1)),d=q(sk(Math.min(r+1,O.nr-1),c)),e=q(sk(Math.min(r+1,O.nr-1),c+1));return[a,b,d,e]};
    const quad=(K,u,v)=>{const p=[0,0,0];for(let c=0;c<3;c++)p[c]=(K[0][c]*(1-u)+K[1][c]*u)*(1-v)+(K[2][c]*(1-u)+K[3][c]*u)*v;return p};this.quad=quad;
    const NN=(q)=>{const o=new Float64Array(O.nr*O.nc*3);for(let r=0;r<O.nr;r++)for(let c=0;c<O.nc;c++){const a=q(sk(r,c+1)),b=q(sk(r,c+O.nc-1)),d=q(sk(Math.min(r+1,O.nr-1),c)),e=q(sk(Math.max(r-1,0),c)),n=nz(cross(sub(a,b),sub(d,e))),k=(r*O.nc+c)*3;o[k]=n[0];o[k+1]=n[1];o[k+2]=n[2]}return o};this.NN=NN;const N0=NN(U);let sg=0;for(let k=0;k<O.nc;k++){const p=U(8*O.nc+k),j=(8*O.nc+k)*3;sg+=N0[j]*p[0]+N0[j+1]*p[1]}this.sg=sg>0?1:-1;
    const nv=(N,r,c,u,v,sg=this.sg)=>{const g=(a,b)=>{const k=sk(Math.min(a,O.nr-1),b)*3;return[N[k],N[k+1],N[k+2]]};return mul(nz(quad([g(r,c),g(r,c+1),g(r+1,c),g(r+1,c+1)],u,v)),sg)};this.nv=nv;
    this.cell=(X,r,c)=>[sk(r,c),sk(r,c+1),sk(Math.min(r+1,O.nr-1),c),sk(Math.min(r+1,O.nr-1),c+1)].map(k=>[X[k*3],X[k*3+1],X[k*3+2]]);
    const tie=(s,U,N0,sg)=>{const p=P(first.get(s));let B=null;const an=Math.atan2(p[0],-p[1]);for(let r=0;r<O.nr-1;r++)for(let c=0;c<O.nc;c++){const K=nrm(0,U,r,c),m=quad(K,.5,.5);const d=len(sub(p,m));if(B&&d>B.d+3)continue;let u=.5,v=.5;for(let it=0;it<5;it++){const q=quad(K,u,v),a=sub(quad(K,1,v),quad(K,0,v)),b=sub(quad(K,u,1),quad(K,u,0)),w=sub(p,q);const aa=dot(a,a),bb=dot(b,b),ab=dot(a,b),wa=dot(w,a),wb=dot(w,b),D_=aa*bb-ab*ab||1e-9;u=cl(u+(wa*bb-wb*ab)/D_,0,1);v=cl(v+(wb*aa-wa*ab)/D_,r==0?-1:0,r==O.nr-2?1.5:1)}const e=len(sub(p,quad(K,u,v)));if(!B||e<B.d)B={d:e,r,c,u,v}}
        const q=quad(nrm(0,U,B.r,B.c),B.u,B.v),n=nv(N0,B.r,B.c,B.u,B.v,sg),t=nz(sub(quad(nrm(0,U,B.r,B.c),1,B.v),quad(nrm(0,U,B.r,B.c),0,B.v))),b=cross(n,t),w=sub(p,q);return{s,r:B.r,c:B.c,u:B.u,v:B.v,h:dot(w,n),a:dot(w,t),b:dot(w,b),z:p[2],an}};
    this.in1=[];for(let k=O.nc*O.nr;k<O.ns;k++)if(first.has(O.sk+k))this.in1.push(tie(O.sk+k,U,N0,this.sg));const U2=k=>P(first.get(O.sk2+k)),M0=NN(U2);sg=0;for(let k=0;k<O.nc;k++){const p=U2(8*O.nc+k),j=(8*O.nc+k)*3;sg+=M0[j]*p[0]+M0[j+1]*p[1]}this.sg2=sg>0?1:-1;this.up2=[];this.in2=[];for(let k=0;k<O.n2;k++)if(first.has(O.sk2+k)){if(k>=O.nc*O.nr) this.in2.push(tie(O.sk2+k,U2,M0,this.sg2))}// the upper skirt keeps its own column on the lower one. The frame comes from a softened net, so a fold that turns never throws the hem around
    const G0=new Float64Array(O.nc*O.nr*3);for(let k=0;k<O.nc*O.nr;k++){const p=U(k);G0[k*3]=p[0];G0[k*3+1]=p[1];G0[k*3+2]=p[2]}const L0=this.blur(G0,OL.b1),S0=this.blur(G0,OL.b2),NS=NN(k=>[S0[k*3],S0[k*3+1],S0[k*3+2]]),az=(A,r,c)=>{const k=sk(r,c)*3;return Math.atan2(A[k],-A[k+1])},G2=new Float64Array(O.nc*O.nr*3);for(let k=0;k<O.nc*O.nr;k++){const p=U2(k);G2[k*3]=p[0];G2[k*3+1]=p[1];G2[k*3+2]=p[2]}const S2=this.blur(G2,OL.b2),wr=a=>a-2*Math.PI*Math.round(a/2/Math.PI);this.colm=[];
    for(let c=0;c<O.nc;c++){const a=az(S2,8,c);let B=null;for(let e=0;e<O.nc;e++){const x=az(S0,8,e),y=wr(az(S0,8,e+1)-x),t=wr(a-x)/y;if(t>=0&&t<1&&Math.abs(wr(a-x))<1&&!B)B=[e,t]}this.colm.push(B||[c,0])}
    for(let k=0;k<O.nc*O.nr;k++){const[c,u]=this.colm[k%O.nc],p=U2(k),zz=r=>S0[sk(r,c)*3+2]*(1-u)+S0[sk(r,c+1)*3+2]*u;let r=0;while(r<O.nr-2&&zz(r+1)>p[2])r++;const v=cl((zz(r)-p[2])/(zz(r)-zz(r+1)),r==0?-1:0,1),q=this.quad(this.cell(L0,r,c),u,v),n=nv(NS,r,c,u,v),t=nz(sub(this.quad(this.cell(S0,r,c),1,v),this.quad(this.cell(S0,r,c),0,v))),t1=nz(sub(t,mul(n,dot(t,n)))),b=cross(n,t1),w=sub(p,q),g=dot(sub(p,this.quad(this.cell(G0,r,c),u,v)),n);this.up2.push({s:O.sk2+k,r,c,u,v,h:dot(w,n),a:dot(w,t1),b:dot(w,b),g:Math.min(OL.gap,g),z:p[2],an:Math.atan2(p[0],-p[1])})}
    const zs=this.up2.map(q=>q.z),z0=Math.min(...zs);this.up2.forEach(q=>q.k=sm(cl((75-q.z)/(75-z0),0,1)));
    // who follows the shirt, and with what share: the four nearest places
    const sp=[];for(let k=0;k<D.nt;k++)if(id.has(o+k))sp.push(id.get(o+k));this.sp=sp;const tieS=i=>{const p=P(i),L=sp.map(k=>[len(sub(U(k),p)),k]).sort((a,b)=>a[0]-b[0]).slice(0,5),w=L.map(([d])=>1/(d+.12)**2),W=w.reduce((a,b)=>a+b);return[i,L.map(([d,k],j)=>[k,w[j]/W])]};
    const seen=new Map,folS=[];for(let i=0;i<this.n;i++){const p=D.part[i];if(!/^(sash|strap|rope)$/.test(p))continue;const key=p+V0[i*3].toFixed(3)+V0[i*3+1].toFixed(3)+V0[i*3+2].toFixed(3);let t=seen.get(key);if(!t){t=tieS(i);seen.set(key,t)}folS.push([i,t[1]])}this.folS=folS;
    // hem of the shirt over the upper skirt: tied to the skirt below, grows from the rope to the hem
    this.low=sp.map(k=>{const p=U(k),w=sm(cl((80.5-p[2])/6,0,1));if(w<=0)return null;const L=[];for(let j=0;j<O.nc*O.nr;j++){const d=len(sub(U(j),p));if(d<9)L.push([d,j])}L.sort((a,b)=>a[0]-b[0]);const M=L.slice(0,6),q=M.map(([d])=>1/(d*d+.4)),Q=q.reduce((a,b)=>a+b,0);let hr=1e9,hb=0;for(let j=0;j<O.nc*11;j++){const d=len(sub(U2(j),p));if(d<hr){hr=d;hb=j}}const hz=dot(sub(p,U2(hb)),mul([M0[hb*3],M0[hb*3+1],M0[hb*3+2]],this.sg2));return[k,w,M.map(([d,j],e)=>[j,q[e]/Q]),null,cl(hz,.25,.8)]}).filter(x=>x);this.lown=this.low.map(([k])=>{const p=U(k);return this.low.map(([j],e)=>[len(sub(U(j),p)),e]).sort((a,b)=>a[0]-b[0]).slice(0,7).map(a=>a[1])});
    // both ends of the strap belong to the bag
    const cb=D.cb;this.stE=[];for(let i=0;i<this.n;i++)if(D.part[i]=='strap'){const p=P(i),w=1-sm(cl((p[2]-D.stz[0]-.8)/6.5,0,1));if(w>.001)this.stE.push([i,w])}
    // smooth shade: faces of the layers that move apart from the bones
    const F={};for(const nm of['skirt','skirt2','tank','sash','strap']){const t=[];for(let e=0;e<this.T.length;e+=3)if(D.part[this.T[e]]==nm)t.push(this.T[e],this.T[e+1],this.T[e+2]);const key=new Map,ix=new Int32Array(this.n).fill(-1);let m=0;for(const i of t)if(ix[i]<0){const s=this.src[i];if(!key.has(s))key.set(s,m++);ix[i]=key.get(s)}F[nm]={t:Int32Array.from(t),ix,m,v:[...new Set(t)]}}this.Fs=F}
  shade(nm){const{t,ix,m,v}=this.Fs[nm],{pos,nor}=this,N=new Float64Array(m*3);for(let e=0;e<t.length;e+=3){const a=t[e]*3,b=t[e+1]*3,c=t[e+2]*3,ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(let k=0;k<3;k++){const o=ix[t[e+k]]*3;N[o]+=x;N[o+1]+=y;N[o+2]+=z}}for(const i of v){const o=ix[i]*3,l=Math.hypot(N[o],N[o+1],N[o+2]);if(l<1e-9)continue;nor[i*3]=N[o]/l;nor[i*3+1]=N[o+1]/l;nor[i*3+2]=N[o+2]/l}}
  // evens a net out along its columns, round and round
  blur(X,n){const O=this.D.ori,nc=O.nc;let A=Float64Array.from(X);for(let i=0;i<n;i++){const B=new Float64Array(A.length);for(let r=0;r<O.nr;r++)for(let c=0;c<nc;c++){const k=(r*nc+c)*3,a=(r*nc+(c+1)%nc)*3,b=(r*nc+(c+nc-1)%nc)*3;for(let e=0;e<3;e++)B[k+e]=A[k+e]*.5+(A[a+e]+A[b+e])*.25}A=B}return A}
  drape(){}
  cloth(){if(!this.sim)this.build();const S=this.sim,{pos,nor}=this,at=this.at,O=this.D.ori,dt=Math.min(this.dt||1/60,1/30);at.forEach((i,k)=>{for(let c=0;c<3;c++){S.pos[k*3+c]=pos[i*3+c];S.nor[k*3+c]=nor[i*3+c]}});const s0=S.pos.slice();
    PH.prototype.cloth.call(S);const X=S.pos,set=(s,p)=>{for(const i of this.cop.get(s)){pos[i*3]=p[0];pos[i*3+1]=p[1];pos[i*3+2]=p[2]}},Rp=this.R[this.ix.pelvis],Pp=this.P[this.ix.pelvis],Hp=this.D.H[this.ix.pelvis];
    for(let k=0;k<O.nc*O.nr;k++)set(O.sk+k,[X[k*3],X[k*3+1],X[k*3+2]]);
    const q3=k=>[X[k*3],X[k*3+1],X[k*3+2]],N=this.NN(q3);
    // the upper skirt lies on the lower one. In a fall, a turn or a jolt it lifts off a little and comes back late
    const v=[0,1,2].map(c=>this.fx?(Pp[c]-this.fx.p[c])/dt:0),yaw=Math.atan2(Rp[3],Rp[0]);if(!this.fx||len(v)>4000)this.fx={p:Pp.slice(),y:yaw,a:0,q:0,t:0,b:new Float64Array(8),c:new Float64Array(8),s:[0,0,0]};const f=this.fx;f.p=Pp.slice();let dy=yaw-f.y;dy-=2*Math.PI*Math.round(dy/2/Math.PI);f.y=yaw;f.t+=dt;for(let c=0;c<3;c++)f.s[c]+=(v[c]-f.s[c])*(1-Math.exp(-dt*12));const sp=Math.hypot(f.s[0],f.s[1]);
    for(let g=0;g<8;g++){const a=g*Math.PI/4+yaw,o=[Math.sin(a),-Math.cos(a)],away=-(f.s[0]*o[0]+f.s[1]*o[1])/560,tg=cl(Math.max(0,-f.s[2])/420+Math.max(0,away)*.55+Math.min(Math.abs(dy/dt)*.05,.4),0,1);f.c[g]+=((tg-f.b[g])*OL.w*OL.w-2*OL.z*OL.w*f.c[g])*dt;f.b[g]=cl(f.b[g]+f.c[g]*dt,0,1.15)}
    const XL=this.blur(X.subarray(0,O.nc*O.nr*3),OL.b1),XS=this.blur(X.subarray(0,O.nc*O.nr*3),OL.b2),NS=this.NN(k=>[XS[k*3],XS[k*3+1],XS[k*3+2]]);const go=(L,X,N,sg,on)=>{for(const q of L){const K=this.cell(on?XS:X,q.r,q.c),p=this.quad(on?this.cell(XL,q.r,q.c):K,q.u,q.v),n=this.nv(N,q.r,q.c,q.u,q.v,sg),t0=sub(this.quad(K,1,q.v),this.quad(K,0,q.v)),t=nz(sub(t0,mul(n,dot(t0,n)))),b=cross(n,t);let h=q.h;if(on){const g=((q.an/Math.PI*4)%8+8)%8,i=Math.floor(g)%8,y=g-Math.floor(g),e=f.b[i]*(1-y)+f.b[(i+1)%8]*y,wv=1+OL.wv*Math.sin(q.an*5+f.t*9-q.z*.25)*cl(sp/300,0,1);h+=OL.fl*e*q.k*wv;let g0=dot(add(sub(p,this.quad(this.cell(X,q.r,q.c),q.u,q.v)),add(mul(n,h),add(mul(t,q.a),mul(b,q.b)))),n);if(g0<q.g)h+=q.g-g0}set(q.s,add(p,add(mul(n,h),add(mul(t,q.a),mul(b,q.b)))))}};
    go(this.in1,X,N,this.sg,0);go(this.up2,X,NS,this.sg,1);{const Y=this.X2||(this.X2=new Float64Array(O.nc*O.nr*3));for(let k=0;k<O.nc*O.nr;k++){const i=this.first.get(O.sk2+k)*3;Y[k*3]=pos[i];Y[k*3+1]=pos[i+1];Y[k*3+2]=pos[i+2]}go(this.in2,Y,this.NN(k=>[Y[k*3],Y[k*3+1],Y[k*3+2]]),this.sg2,0)}
    // the shirt: its own soft lag from the net, and below the rope it goes where the skirts go
    const at0=j=>{const d=[S.V0[j*3]-Hp[0],S.V0[j*3+1]-Hp[1],S.V0[j*3+2]-Hp[2]];return add(Pp,mv(Rp,d))},dk=this.dk||(this.dk=new Float64Array(O.nc*O.nr*3));for(let k=0;k<O.nc*O.nr;k++){const a=at0(k);for(let c=0;c<3;c++)dk[k*3+c]=X[k*3+c]-a[c]}
    for(const[k,w,L]of this.low){const d=[0,0,0];for(const[j,q]of L)for(let c=0;c<3;c++)d[c]+=dk[j*3+c]*q;const a=at0(k);for(let c=0;c<3;c++)X[k*3+c]+=(a[c]+d[c]*1.0-X[k*3+c])*w}
    // the hem of the shirt always lies on the upper skirt
    {const Y=this.X2,M=this.NN(k=>[Y[k*3],Y[k*3+1],Y[k*3+2]]),sg=this.sg2;for(const o of this.low){const[k,w]=o;if(w<.02)continue;const p=[X[k*3],X[k*3+1],X[k*3+2]];let m=1e9,b=0;for(let j=0;j<O.nc*11;j++){const d=(Y[j*3]-p[0])**2+(Y[j*3+1]-p[1])**2+(Y[j*3+2]-p[2])**2;if(d<m){m=d;b=j}}const n=[M[b*3]*sg,M[b*3+1]*sg,M[b*3+2]*sg],h=(p[0]-Y[b*3])*n[0]+(p[1]-Y[b*3+1])*n[1]+(p[2]-Y[b*3+2])*n[2],f=cl(o[4]-h,0,5)*sm(cl(w*2.2,0,1));o[3]=[n[0]*f,n[1]*f,n[2]*f]}
      for(let i=0;i<3;i++){const G=this.low.map(o=>o[3]||[0,0,0]);this.low.forEach((o,a)=>{const L=this.lown[a];let v=[0,0,0];for(const j of L)v=add(v,G[j]);v=mul(v,1/L.length);const g=G[a];o[3]=len(v)>len(g)?add(mul(g,.4),mul(v,.6)):g})}
      for(const o of this.low)if(o[3])for(let c=0;c<3;c++)X[o[0]*3+c]+=o[3][c]}
    for(const k of this.sp)set(this.src[at[k]],[X[k*3],X[k*3+1],X[k*3+2]]);
    // sash, strap and rope lie on the shirt and take every way it goes
    for(const[i,L]of this.folS)for(let c=0;c<3;c++){let d=0;for(const[k,w]of L)d+=w*(X[k*3+c]-s0[k*3+c]);pos[i*3+c]+=d}
    this.ends();for(const k of['skirt','skirt2','tank','sash','strap'])this.shade(k)}
  // the bag hangs behind the right hip from both ends of the strap. It swings like a weight, and the skirt pushes it out, never goes through it
  sway(dt){const D=this.D,X=this.ix,H=D.H,R=this.R,P=this.P,B=D.cb,V=B.pv,by=b=>add(P[X[b]],mv(R[X[b]],sub(V,H[X[b]]))),p=add(mul(by('pelvis'),.6),mul(by('spine_03'),.4)),Rp=R[X.pelvis],yaw=Math.atan2(Rp[3],Rp[0]),c=Math.cos(yaw),n=Math.sin(yaw),Ry=[c,-n,0,n,c,0,0,0,1],up=[Rp[2],Rp[5],Rp[8]];
    let S=this.bs;if(!S||len(sub(p,S.p))>60)S=this.bs={p:p.slice(),v:[0,0,0],a:[0,0],q:[0,0],l:0,wm:4};
    const v=mul(sub(p,S.p),1/dt),acc=S.wm>0?[0,0,0]:mul(sub(v,S.v),1/dt).map(x=>cl(x,-4200,4200));S.wm=Math.max(0,S.wm-1);S.p=p.slice();S.v=v;const L=(m,w)=>[m[0]*w[0]+m[3]*w[1]+m[6]*w[2],m[1]*w[0]+m[4]*w[1]+m[7]*w[2]],al=L(Ry,acc),vl=L(Ry,v),ul=L(Ry,up),N=3,h=dt/N,tg=[-vl[0]*BG.wd-ul[0]*BG.tw,-vl[1]*BG.wd-ul[1]*BG.tw],o=B.o;
    for(let i=0;i<N;i++)for(let k=0;k<2;k++){S.q[k]+=(-(S.a[k]-tg[k])*BG.w*BG.w-2*BG.z*BG.w*S.q[k]-al[k]*BG.ac)*h;S.a[k]+=S.q[k]*h;const m=BG.mx*D2;if(Math.abs(S.a[k])>m){S.a[k]=Math.sign(S.a[k])*m;S.q[k]*=-.2}}
    const e=S.a[0]*o[0]+S.a[1]*o[1];if(e<0){S.a[0]-=e*o[0];S.a[1]-=e*o[1];const u=S.q[0]*o[0]+S.q[1]*o[1];if(u<0){S.q[0]-=u*o[0]*1.2;S.q[1]-=u*o[1]*1.2}}
    this.by={p,Ry,o,V};this.bagset(S.l)}
  bagset(l){const{p,Ry,o,V}=this.by,S=this.bs,H=this.D.H,a=S.a[0]+o[0]*l,b=S.a[1]+o[1]*l,g=Math.hypot(a,b),M=mm(Ry,g<1e-5?I:rod([-b/g,a/g,0],-g));for(const k of['bag_root','bag_01','bag_02']){const i=this.ix[k];this.R[i]=M;this.P[i]=add(p,mv(M,sub(H[i],V)))}this.bm={M,p}}
  // after the skirt has moved: how far must the bag turn so that nothing of the skirt lies behind its back. Then strap ends and bag go there
  bagfit(dt){const D=this.D,B=D.cb,X=this.sim.pos,O=D.ori,S=this.bs,{Ry,o,p,V}=this.by,pos=this.pos;const need=()=>{const M=this.bm.M;let m=-1;const t=mv(M,[B.s[0],B.s[1],0]),u=mv(M,[o[0],o[1],0]),z=mv(M,[0,0,1]);for(const q of this.up2){const i=this.first.get(q.s)*3,d=[pos[i]-p[0],pos[i+1]-p[1],pos[i+2]-p[2]],s=dot(d,t);if(Math.abs(s-this.bo[0])>B.wd-.6)continue;const e=-dot(d,z);if(e<2.5||e>B.h+3)continue;const w=dot(d,u)+.25-this.bo[1];const a=Math.atan2(w,e);if(a>m)m=a}return m};
    if(!this.bo){const c=sub(B.C,V);this.bo=[c[0]*B.s[0]+c[1]*B.s[1],B.back+sub(B.C,V)[0]*0+(D.H[this.ix.bag_02][0]-V[0])*o[0]+(D.H[this.ix.bag_02][1]-V[1])*o[1]]}
    let l=S.l;this.bagset(l);const n0=need();let t=Math.max(0,l+n0);t=Math.min(t,95*D2);S.l=t>l?l+(t-l)*(1-Math.exp(-dt*40)):l+(t-l)*(1-Math.exp(-dt*BG.dn));this.bagset(S.l)}
  ends(){const D=this.D,{pos,nor}=this,V0=this.V0||this.V,dt=this.dt||1/60,j=this.ix.bag_01,R0=this.R[j],P0=this.P[j].slice();this.bagfit(dt);const M=this.R[j],Q=mm(M,tr(R0)),P1=this.P[j],g=this.bagv||(this.bagv=D.part.reduce((a,p,i)=>(p=='bag'&&a.push(i),a),[]));
    for(const i of g){const k=i*3,q=mv(Q,[pos[k]-P0[0],pos[k+1]-P0[1],pos[k+2]-P0[2]]),m=mv(Q,[nor[k],nor[k+1],nor[k+2]]);for(let c=0;c<3;c++){pos[k+c]=P1[c]+q[c];nor[k+c]=m[c]}}
    const H=D.H[j];for(const[i,w]of this.stE){const k=i*3,q=add(P1,mv(M,[V0[k]-H[0],V0[k+1]-H[1],V0[k+2]-H[2]]));for(let c=0;c<3;c++)pos[k+c]+=(q[c]-pos[k+c])*w}}
  // the right arm keeps clear of the bag
  wide(){const B=this.bm;if(!B)return;const I0=this.D.cb,V=I0.pv,S=this.skirt.P,c=add(B.p,mv(B.M,sub(I0.C,V))),ax=[[I0.s[0],I0.s[1],0],[I0.o[0],I0.o[1],0],[0,0,1]].map(a=>mv(B.M,a)),m=this.P[this.ix.pelvis],up=mv(this.R[this.ix.pelvis],[0,0,1]);
    for(const k of[5,6,7])for(let j=0;j<5;j++){const p=S[k][j],t=dot(sub(p,m),up),o=add(m,mul(up,t)),d=nz(sub(p,o)),q=ax.map(a=>dot(sub(o,c),a)),e=ax.map(a=>dot(d,a));let A=0,b=0,C=-1;for(let i=0;i<3;i++){A+=(e[i]/BG.r[i])**2;b+=q[i]*e[i]/BG.r[i]**2;C+=(q[i]/BG.r[i])**2}const D_=b*b-A*C;if(D_<=0)continue;const s=(-b+Math.sqrt(D_))/A;if(s>dot(sub(p,o),d))S[k][j]=add(o,mul(d,s))}}
  run(B,dt,gz){dt=dt||1/60;this.dt=dt;this.sh=B.sh;this.fl=gz?gz(B.P.pelvis[0],B.P.pelvis[1],B.P.pelvis[2]):0;this.bones(B,dt,gz);this.sway(dt);const K=this.skirt,P0=K.P;K.P=P0.map(r=>r.map(p=>p.slice()));this.wide();this.arms(dt);K.P=P0;this.folds(dt);this.skin();this.ground();this.bag(dt,B);if(this.D.lk)this.lock(dt)}
  fine(){return this}
'''+meth('body')+meth('around')+meth('push')+meth('lock')+meth('hand')+'''}
'''+near3+'''Object.assign(G,{OriangHero:Oriang,OriangLayers:OL,HairSet:HT,BagSet:BG});
})(typeof window!='undefined'?window:globalThis);
'''
open('oriang.js','w').write(s);print(len(s))
