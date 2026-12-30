// how far the straps of the sando stand off the skin on top of the shoulder. node strapgap.js
const d='./site/';for(const f of['core','narda','drape','armpit','paeng'])require(d+f+'.js');const N=require(d+'paeng.json'),C=[...require('../nrd/clips_nf.js'),...require('../nrd/clips_shot.js')];
const P=new KidPlayer(N.K,[]),H=new PaengHero(N).fine('pae'),V=H.V0||H.V,st=i=>{P.update(Object.assign({mx:0,my:0,yaw:0,pitch:-7},i),1/60);H.run(P.B,1/60,(x,y,z)=>P.gz(x,y,z))};
const tk=[],sk=[];for(let i=0;i<N.n;i++){const z=V[i*3+2];if(N.part[i]=='tank'&&z>112)tk.push(i);if(/^(chest|arm_l|arm_r)$/.test(N.part[i])&&z>104)sk.push(i)}
const gap=(p,n)=>tk.map(i=>{let b=1e9,q=0;for(const k of sk){const e=(p[k*3]-p[i*3])**2+(p[k*3+1]-p[i*3+1])**2+(p[k*3+2]-p[i*3+2])**2;if(e<b){b=e;q=k}}return{i,g:(p[i*3]-p[q*3])*n[q*3]+(p[i*3+1]-p[q*3+1])*n[q*3+1]+(p[i*3+2]-p[q*3+2])*n[q*3+2],q}});
const sh=(n,p,nn)=>{const g=gap(p,nn).sort((a,b)=>b.g-a.g);console.log(n,'most',g[0].g.toFixed(2),'over 1 cm:',g.filter(a=>a.g>1).length,'of',g.length,'in skin',g.filter(a=>a.g<0).length);for(const a of g.slice(0,6))console.log('   ',a.g.toFixed(2),[0,1,2].map(c=>V[a.i*3+c].toFixed(1)).join(),'src',H.src[a.i])};
sh('rest',V,H.N0);for(let i=0;i<60;i++)st({});sh('idle',H.pos,H.nor);
