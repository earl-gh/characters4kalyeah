// node dump.js SITEdir/ out.json [frames] : points and normals of the hero while he stands
const d=require('path').resolve(process.argv[2])+'/',fs=require('fs');for(const f of['core','narda','jumong'])require(d+f+'.js');try{require(d+'armpit.js')}catch(e){console.log('no armpit',e.message)}
const N=JSON.parse(fs.readFileSync(d+'jumong.json')),P=new KidPlayer(N.K,[]),H=new JumongHero(N);const mv=process.env.MV?JSON.parse(process.env.MV):{};for(let i=0;i<+(process.argv[4]||60);i++){P.update(Object.assign({mx:0,my:0,yaw:0,pitch:-7},mv),1/60);H.run(P.B,1/60,(x,y,z)=>P.gz(x,y,z))}
fs.writeFileSync(process.argv[3],JSON.stringify({p:[...H.pos],n:[...H.nor],n0:[...H.N0||[]],R:H.R[H.ix.spine_03],o:H.P[H.ix.spine_03],h:N.H[H.ix.spine_03]}));
