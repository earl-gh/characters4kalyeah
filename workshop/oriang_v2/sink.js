// hair that is really under the cloth: from the hair point straight out along the cloth normal the cloth is met from inside, and it is the outer face. node sink.js clip..
const d='./site/';for(const f of['core','narda'])require(d+f+'.js');require(process.env.JS||d+'oriang.js');const J=require(d+'oriang.json'),CS=[...require('../nrd/clips_nf.js'),...require('../nrd/clips_shot.js')];
for(const k of process.argv.slice(2)){const N=JSON.parse(JSON.stringify(J)),pt=N.part,c=CS[k],P=new KidPlayer(N.K,[]),H=new OriangHero(N),T=H.T,V0=H.V0||H.V,N0=H.N0,o0=H.D.of,oT=[];
const outer=i=>N0[i*3]*V0[i*3]+N0[i*3+1]*(V0[i*3+1]-1)+Math.max(0,N0[i*3+2])*12>.2*Math.hypot(V0[i*3],V0[i*3+1]-1);
for(let t=0;t<T.length;t+=3){const a=T[t];if((pt[a]=='tank'||pt[a]=='sash')&&V0[a*3+2]>92&&outer(a)&&outer(T[t+1])&&outer(T[t+2]))oT.push(t)}
const seen=new Set,hv=[];for(let i=0;i<H.n;i++)if(pt[i]=='hair'&&V0[i*3+2]<126){const q=[0,1,2].map(e=>V0[i*3+e].toFixed(2)).join();if(!seen.has(q)){seen.add(q);hv.push(i)}}
const fr=Math.min(400,Math.round((c.T||6)*60));let F=0,su=0,mx=0,w=0,wc=0,wf=0;const pos=H.pos;
for(let q=0;q<fr;q++){P.update(Object.assign({mx:0,my:0,yaw:0,pitch:-7},c.fn(q/60)),1/60);H.run(P.B,1/60,(x,y,z)=>P.gz(x,y,z));if(q%8||q<24)continue;F++;
const tr=oT.map(t=>{const a=T[t]*3,b=T[t+1]*3,e=T[t+2]*3,m=[0,1,2].map(g=>(pos[a+g]+pos[b+g]+pos[e+g])/3),u=[0,1,2].map(g=>pos[b+g]-pos[a+g]),v=[0,1,2].map(g=>pos[e+g]-pos[a+g]),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...n)||1;return[m,n.map(x=>x/l),Math.sqrt(l)]});
const C=3,G=new Map,ky=(x,y,z)=>x*73856093^y*19349663^z*83492791;tr.forEach(x=>{const g=ky(...x[0].map(v=>Math.floor(v/C)));(G.get(g)||G.set(g,[]).get(g)).push(x)});let n=0;
for(const i of hv){const p=[pos[i*3],pos[i*3+1],pos[i*3+2]],b=p.map(v=>Math.floor(v/C));let best=1e9,h=0;for(let x=-1;x<2;x++)for(let y=-1;y<2;y++)for(let z=-1;z<2;z++)for(const[m,nn,s]of G.get(ky(b[0]+x,b[1]+y,b[2]+z))||[]){const D=[p[0]-m[0],p[1]-m[1],p[2]-m[2]],dd=D[0]**2+D[1]**2+D[2]**2;if(dd<best){best=dd;const e=D[0]*nn[0]+D[1]*nn[1]+D[2]*nn[2];h=dd-e*e<s*s*.8?e:9}}if(h<-.3&&h>-3){n++;if(-h>mx){mx=-h;w=q}}}
su+=n/hv.length;if(n>wc){wc=n;wf=q}}
console.log(k,'hair under cloth mean',(100*su/F).toFixed(2)+'%','worst frame',wf,(100*wc/hv.length).toFixed(1)+'%','deepest',mx.toFixed(1),'cm f'+w)}
