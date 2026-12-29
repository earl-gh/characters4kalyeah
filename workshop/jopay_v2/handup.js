// height of the left hand against the chin with and without the arm rule, and hand depth in the bag. node handup.js clip from to
const d='./site/';for(const f of['core','narda','drape','armpit','jopay'])require(d+f+'.js');const N=require(d+'jopay.json'),CS=[...require('../nrd/clips_nf.js'),...require('../nrd/clips_shot.js')],[,,k,a,b]=process.argv,c=CS[+k];
const P=new KidPlayer(N.K,[]),H=new JopayHero(N);H.hems=()=>{};H.cloth=()=>{};const st=i=>{P.update(Object.assign({mx:0,my:0,yaw:0,pitch:-7},i),1/60);const raw=P.B;H.run(raw,1/60,(x,y,z)=>P.gz(x,y,z))};for(let i=0;i<20;i++)st({});
let o='';for(let f=0;f<+b;f++){st(c.fn(f/60+1e-7));if(f<+a||f%2)continue;const h=H.P[H.ix.hand_l],e=H.P[H.ix.head];o+=f+':'+(h[2]-e[2]).toFixed(0)+'/'+(H.aw||0).toFixed(0)+' '}console.log(o)
