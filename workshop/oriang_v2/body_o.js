class Oriang extends PH{
  constructor(N){N.part=N.part.map(p=>p=='skA'?'skirt':p);super(N);this.V=dec(N.v,Float32Array);this.hair=new Hair(N);this.slim();this.DP={T:this.T,grp:N.grp,run(){}};
    const O=[...Array(8).keys()].map(i=>[Math.sin(i*Math.PI/4),-Math.cos(i*Math.PI/4),0]),z4=()=>O.map(()=>[0,0,0,0]),me=this;
    this.skirt={P:null,S:O.map(()=>[1,1,1,1]),O,a:z4(),f0:z4(),pv:[0,0],reset:()=>{me.MB=null;me.pp=null;me.CB=null},step:B=>{const X=me.ix,Rp=B.R.pelvis,Pp=B.P.pelvis;me.skirt.P=C8.map(q=>[1,2,3].map(j=>add(Pp,mv(Rp,sub(N.H[X['skirt_'+q+'_0'+j]],N.H[X.pelvis])))));return C8.map(()=>[Rp,Rp,Rp,Rp])}}}
  // the body inside the clothes is a little slimmer than the skin that shows, so it never looks out. Only where cloth covers it at rest
  slim(){const{V,D}=this,H=D.H,X=this.ix,g=(i,a,b,k)=>{const j=i*3,p=[V[j],V[j+1],V[j+2]],u=sub(b,a),t=cl(dot(sub(p,a),u)/dot(u,u),-.2,1),c=add(a,mul(u,t)),d=sub(p,c),l=len(d)||1,m=Math.min(k,l*.35);for(let e=0;e<3;e++)V[j+e]-=d[e]/l*m};
    D.part.forEach((p,i)=>{const z=V[i*3+2],q=V[i*3]>0?'l':'r';if(p=='leg'&&z>21)z>H[X.calf_l][2]?g(i,H[X['thigh_'+q]],H[X['calf_'+q]],1.7):g(i,H[X['calf_'+q]],H[X['foot_'+q]],1.7*sm(cl((z-21)/9,0,1)))})}
  hull(dt){const{p,wi,ww}=this.D.hull,H=this.D.H,q=p.map((v,i)=>{let o=[0,0,0];for(let e=0;e<4;e++){const w=ww[i][e];if(!w)continue;const b=wi[i][e];o=add(o,mul(add(this.P[b],mv(this.R[b],sub(v,H[b]))),w))}return o}),c=this.P[this.ix.pelvis];
    // the lower lines of the hull are the real skirt of the moment before
    if(this.MB&&this.MB.sk.gp){const S=this.MB.sk,d=sub(c,this.pp||c);for(let k=0;k<8;k++){q[k*5+3]=add(S.x[2*S.C+k*5],add(d,mul(mv(this.R[this.ix.pelvis],this.skirt.O[k]),1.6)));q[k*5+4]=add(S.x[5*S.C+k*5],add(d,mul(mv(this.R[this.ix.pelvis],this.skirt.O[k]),1.6)))}}
    this.skirt.P=[...Array(8).keys()].map(k=>q.slice(k*5,k*5+5));this.skirt.pv=this.pp?[(c[0]-this.pp[0])/dt,(c[1]-this.pp[1])/dt]:[0,0];this.pp=c.slice();this.skirt.a[7][0]=0}
  chin(dt){const S=this.sh,w=S&&(S.wl>.02||S.sq>.02||S.open>.02||S.gw>.02&&S.s)?0:1,h=this.ix.head;this.cu=(this.cu===undefined?w:this.cu+(w-this.cu)*(1-Math.exp(-dt*9)));if(this.cu>.002)this.R[h]=mm(this.R[h],rod([1,0,0],-OT.chin*D2*this.cu))}
  run(B,dt,gz){dt=dt||1/60;this.dt=dt;this.sh=B.sh;this.fl=gz?gz(B.P.pelvis[0],B.P.pelvis[1],B.P.pelvis[2]):0;B.R.bag_root=B.R.bag_01=B.R.bag_02=B.R.pelvis;this.bones(B,dt,gz);this.chin(dt);this.hull(dt);this.arms(dt);this.folds(dt);this.skin();this.bag(dt,B);this.ground()}
  // legs, hips and the edge of the rolled cuff as round solids
  solids(){const X=this.ix,P=this.P,R=this.R,S=[];for(const q of'lr'){const h=P[X['thigh_'+q]],k=P[X['calf_'+q]],f=P[X['foot_'+q]],b=P[X['ball_'+q]],Rt=R[X['thigh_'+q]],Rc=R[X['calf_'+q]],m=add(mul(k,.38),mul(f,.62));S.push({a:h,b:k,r0:9.6,r1:9.4,R:Rt},{a:k,b:m,r0:9.3,r1:9.6,R:Rc,up:1},{a:m,b:add(mul(k,.2),mul(f,.8)),r0:9.8,r1:9.8,R:Rc,up:1},{a:f,b,r0:4.6,r1:3.8,R:Rc,up:1})}
    const Rp=R[X.pelvis],o=add(P[X.pelvis],mv(Rp,[0,1.4,-8.5])),s=mv(Rp,[4.6,0,0]);S.push({a:add(o,s),b:sub(o,s),r0:9.9,r1:9.9,R:Rp});for(const s of S){s.d=sub(s.b,s.a);s.l2=dot(s.d,s.d)||1;s.u=nz(s.d)}return S}
  build(){const D=this.D,V0=this.V0||this.V,N0=this.N0,X=this.ix,b0={};D.part.forEach((p,i)=>{const s=this.src[i];if(s>=0)(b0[p]=b0[p]||new Map).set(s,i)});this.bp=b0;const at=i=>[V0[i*3],V0[i*3+1],V0[i*3+2]],M=this.MB={};
    // the smooth sheet: the green skirt without its folds, only the slow outline round the body stays
    const o=D.of.skB[0],R=D.sk.B.R,C=D.sk.B.C,G=[];for(let r=0;r<R;r+=2){const f=[...Array(4)].map(()=>[0,0]),q=[],z=[];for(let c=0;c<C;c++){const p=at(b0.skB.get(o+r*C+c)),l=Math.hypot(p[0],p[1]+.6);q.push(l);z.push(p[2]);for(let k=0;k<4;k++){const a=k*c*2*Math.PI/C;f[k][0]+=l*Math.cos(a)*(k?2:1)/C;f[k][1]+=l*Math.sin(a)*(k?2:1)/C}}const zm=z.reduce((a,b)=>a+b)/C;for(let c=0;c<40;c++){const a=c*2*Math.PI/40;let l=0;for(let k=0;k<4;k++)l+=f[k][0]*Math.cos(k*a)+f[k][1]*Math.sin(k*a);G.push([Math.sin(a)*l,-.6-Math.cos(a)*l,zm])}}
    const nr=G.length/40;const ws=G.map(p=>{const t=sm(cl((76-p[2])/30,0,1))*.35,l=sm(cl((p[0]+6)/12,0,1));return[[X.pelvis,1-t],[X.thigh_l,t*l],[X.thigh_r,t*(1-l)]].filter(w=>w[1]>1e-4)});
    M.sk=new Sheet(40,G,ws,{pad:ST.pad,w0:G.map((p,i)=>{const r=Math.floor(i/40);return r==0?30:r==1?8:r==2?2.2:1}),fr:G.map((p,i)=>cl((Math.floor(i/40)-1)/3,0,1))});
    // the lower part of the shirt: outline of the outer cloth at eight heights
    const T=[];for(const[s,i]of b0.tank)if(s-D.of.tank[0]<D.nt)T.push(at(i));const zs=[71,74,77,80,83,86,89,92],Q=[];for(const z of zs)for(let c=0;c<40;c++){const a=c*2*Math.PI/40;let w=0,l=0;for(const p of T){if(Math.abs(p[2]-z)>4.5||Math.hypot(p[0],p[1])>19)continue;let d=Math.atan2(p[0],-(p[1]-.2))-a;d=Math.atan2(Math.sin(d),Math.cos(d))*14;const g=Math.exp(-(d*d+(p[2]-z)**2)/3.5);w+=g;l+=g*Math.hypot(p[0],p[1]-.2)}l/=w;Q.push([Math.sin(a)*l,.2-Math.cos(a)*l,z])}
    // the same bones as the shirt: mean of the near shirt points
    const TI=[];for(const[s,i]of b0.tank)if(s-D.of.tank[0]<D.nt)TI.push(i);const wq=Q.map(p=>{const m=new Map;let s=0;for(const i of TI){const d=len(sub(at(i),p));if(d>5)continue;const g=Math.exp(-d*d/5);for(let e=0;e<4;e++){const w=this.ww[i*4+e];if(w){m.set(this.wi[i*4+e],(m.get(this.wi[i*4+e])||0)+w*g);s+=w*g}}}return[...m].sort((a,b)=>b[1]-a[1]).slice(0,4).map(([b,w])=>[b,w/s])});
    M.sh=new Sheet(40,Q,wq,{pad:3.0,wx:16,wind:.35,w0:Q.map((p,i)=>1+cl((p[2]-74)/4,0,1)*3+cl((p[2]-82)/6,0,1)*20),fr:Q.map(p=>.45*sm(cl((83-p[2])/10,0,1)))});M.sh.o=Q.map(p=>nz([p[0],p[1]-.2,0]));
    // every point of both skirts: its place on the sheet and its height over it
    const zr=[...Array(nr).keys()].map(r=>G[r*40][2]),row=z=>{let r=0;while(r<nr-2&&zr[r+1]>z)r++;return r+(zr[r]-z)/(zr[r]-zr[r+1])};M.v=[];
    for(const[nm,id,Cn]of[['skB','B',72],['skirt','A',72]]){const o=D.of['sk'+id][0],Rn=D.sk[id].R,zz=id=='A'?r=>76-(76-53.2)*r/(Rn-1):r=>76-(76-40.6)*r/(Rn-1),L=[];for(const[s]of b0[nm]){const k=s-o,r=k<Rn*Cn?Math.floor(k/Cn):Rn-1,c=k%Cn,sp=spot(40,nr,c*40/Cn,row(zz(r))),[p,a,n,t]=evalAt(sp,G),d=sub(at(b0[nm].get(s)),p);L.push({s,sp,a:dot(d,a),n:dot(d,n),t:dot(d,t),r,k})}
      // height = middle of the row + fold
      for(let r=0;r<Rn;r++){const q=L.filter(e=>e.k<Rn*Cn&&e.r==r),m=q.reduce((a,e)=>a+e.n,0)/q.length;L.forEach(e=>{if(e.r==r)e.m=m})}
      const by=new Map(L.map(e=>[e.s,e]));this.D.part.forEach((p,i)=>{if(p!=nm||this.src[i]<0)return;const e=by.get(this.src[i]);M.v.push([i,e])});L.forEach(e=>{e.p=null;e.f=e.n-e.m;e.A=id=='A'});M[id]=L}
    // everything that lies on the shirt moves with its lower part
    M.on=[];const wrap=i=>{const p=at(i);if(p[2]>=92)return;const u=(Math.atan2(p[0],-(p[1]-.2))/(2*Math.PI)*40+40)%40;M.on.push([i,spot(40,8,u,(cl(p[2],71,92)-71)/3),1])};
    D.part.forEach((p,i)=>{if((p=='tank'&&Math.hypot(V0[i*3],V0[i*3+1])<19.2)||p=='sash'||p=='strap_b'||p=='rope')wrap(i)});
    // nets for the light
    this.nets=['skB','skirt','tank','sash','strap_b','rope'].map(p=>this.net(p));
    this.pt=[];D.part.forEach((p,i)=>{if(p=='pants')this.pt.push(i)})}
  net(nm){const D=this.D,V=this.V0||this.V,T=this.T,id=new Map,g=new Int32Array(this.n).fill(-1),v=[];let n=0;D.part.forEach((p,i)=>{if(p!=nm)return;const k=this.src[i]>=0?'s'+this.src[i]:[0,1,2].map(e=>V[i*3+e].toFixed(2)).join();let j=id.get(k);if(j===undefined)id.set(k,j=n++);g[i]=j;v.push(i)});const t=[];for(let e=0;e<T.length;e+=3)if(g[T[e]]>=0)t.push(T[e],T[e+1],T[e+2]);return{nm,n,g,v,t,N:new Float64Array(n*3)}}
  light(q){const{pos,nor}=this,{g,t,N,v}=q;N.fill(0);for(let e=0;e<t.length;e+=3){const a=t[e]*3,b=t[e+1]*3,c=t[e+2]*3,ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(let k=0;k<3;k++){const j=g[t[e+k]]*3;N[j]+=x;N[j+1]+=y;N[j+2]+=z}}for(const i of v){const j=g[i]*3,l=Math.sqrt(N[j]*N[j]+N[j+1]*N[j+1]+N[j+2]*N[j+2])||1;nor[i*3]=N[j]/l;nor[i*3+1]=N[j+1]/l;nor[i*3+2]=N[j+2]/l}}
  cloth(){const dt=Math.min(this.dt||1/60,1/20),{pos}=this;if(!this.MB)this.build();const M=this.MB,S=this.solids(),S0=this.S0||S;this.S0=S;M.sk.step(this,dt,S0,S,this.fl);
    // the shirt lies on what the skirt lies on, one step further out
    M.sh.step(this,dt,S0,S,this.fl);
    const x=M.sk.x,F=M.sk.F;for(const L of[M.B,M.A])for(const e of L){const[p,a,n,t]=evalAt(e.sp,x);let f=0;for(let k=0;k<e.sp.i.length;k++)f+=e.sp.w[k]*F[e.sp.i[k]];f=cl(f,.1,1.32);const h=e.m+e.f*f;e.p=[p[0]+a[0]*e.a+n[0]*h+t[0]*e.t,p[1]+a[1]*e.a+n[1]*h+t[1]*e.t,p[2]+a[2]*e.a+n[2]*h+t[2]*e.t];if(e.p[2]<this.fl+.25)e.p[2]=this.fl+.25}
    for(const[i,e]of M.v){pos[i*3]=e.p[0];pos[i*3+1]=e.p[1];pos[i*3+2]=e.p[2]}
    const d=M.sh.x.map((p,i)=>sub(p,M.sh.g[i]));for(const[i,s]of M.on){let a=0,b=0,c=0;for(let k=0;k<s.i.length;k++){const q=d[s.i[k]],w=s.w[k];a+=w*q[0];b+=w*q[1];c+=w*q[2]}pos[i*3]+=a;pos[i*3+1]+=b;pos[i*3+2]+=c}
    for(const i of this.pt){const h=pos[i*3+2]-this.fl-.4;if(h<0)pos[i*3+2]=this.fl+.4*Math.exp(h/.4)}
    for(const q of this.nets)this.light(q)}
}
