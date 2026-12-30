// ankle and toe joints in a move: up/down, tilt to the side, twist, toe bend, and girth of the skin round the ankle against rest.
// node ankle.js SITE JSON JSNAME CLASS clip last step
const [,,S,J,F,C,k,la,sp]=process.argv,p=require('path').resolve(S)+'/',fs=require('fs');for(const f of['core','narda','drape','armpit',...(F=='jopay'?['bagset','bagswing']:[]),F])if(fs.existsSync(p+f+'.js'))require(p+f+'.js');
const N=JSON.parse(fs.readFileSync(p+J)),CS=[...require('../nrd/clips_nf.js'),...require('../nrd/clips_shot.js')],c=CS[+k],P=new KidPlayer(N.K,[]),H=new(globalThis[C])(N);H.hems=()=>{};
const st=i=>{P.update(Object.assign({mx:0,my:0,yaw:0,pitch:-7},i),1/60);H.run(P.B,1/60,(x,y,z)=>P.gz(x,y,z))};
const {mm,tr}=KidMath,D2=Math.PI/180,X=H.ix,V=H.V,n=N.part.length;
const ring={};for(const q of'lr'){const a=H.h('foot_'+q),b=H.h('calf_'+q),u=[0,1,2].map(e=>b[e]-a[e]),L=Math.hypot(...u);ring[q]=[-.05,.03,.12,.22,.4].map(t=>{const I=[];for(let i=0;i<n;i++){if(N.part[i]!='leg'||(V[i*3]>0)!=(q=='l'))continue;const d=[0,1,2].map(e=>V[i*3+e]-a[e]),h=(d[0]*u[0]+d[1]*u[1]+d[2]*u[2])/L;if(Math.abs(h-t*L)<1.1&&Math.hypot(...d)<L*.6)I.push(i)}return I})}
// thickness of a slice: mean distance from its own middle line
const area=(A,I)=>{let m=[0,0,0];for(const i of I)for(let e=0;e<3;e++)m[e]+=A[i*3+e]/I.length;let s=0;for(const i of I)s+=Math.hypot(...[0,1,2].map(e=>A[i*3+e]-m[e]));return s/I.length};
for(let i=0;i<20;i++)st({});
for(let f=0;f<=+la;f++){st(c.fn(f/60+1e-7));if(f%+sp)continue;let o='f'+String(f).padStart(4)+' ';
 for(const q of'lr'){const M=mm(tr(P.B.R['calf_'+q]),P.B.R['foot_'+q]),T=mm(tr(P.B.R['foot_'+q]),P.B.R['ball_'+q]);
  // M = hinge about x, then tilt about y, then twist about z
  const tw=Math.atan2(M[3],M[4])/D2,up=Math.atan2(-M[5],M[8])/D2,ti=Math.asin(Math.max(-1,Math.min(1,M[2])))/D2,toe=Math.atan2(-T[5],T[8])/D2;
  o+=` ${q}: hinge ${up.toFixed(0).padStart(4)} tilt ${ti.toFixed(0).padStart(4)} twist ${tw.toFixed(0).padStart(4)} toe ${toe.toFixed(0).padStart(4)} | `+ring[q].map(I=>(area(H.pos,I)/area(V,I)).toFixed(2)).join(' ')}
 console.log(o)}
