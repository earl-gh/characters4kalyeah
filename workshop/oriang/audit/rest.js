// original in the rest pose, no perspective. node rest.js out.png mode cx cz half W angle...   mode: tex flat gray wire
const {chromium}=require('playwright'),fs=require('fs');const [,,out,mode,cx,cz,h,PX,...A]=process.argv;
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const w=+PX,p=await b.newPage({viewport:{width:w*Math.min(4,A.length),height:w*Math.ceil(A.length/4)}});
p.on('pageerror',e=>console.log(e.message));await p.setContent('<body style="margin:0;font-size:0">');await p.addScriptTag({path:'../ORI/site/three.min.js'});
const D=JSON.parse(fs.readFileSync('rest.json')),T='data:image/png;base64,'+fs.readFileSync('../ORI/site/a.png').toString('base64');
await p.evaluate(async([D,T,mode,cx,cz,h,w,A])=>{const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(w,w);R.outputEncoding=THREE.sRGBEncoding;const S=new THREE.Scene();S.background=new THREE.Color(0xb9b9b9);
const t=await new THREE.TextureLoader().loadAsync(T);t.encoding=THREE.sRGBEncoding;t.colorSpace='srgb';t.anisotropy=8;
const mk=(k,m)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(D['p'+k],3));g.setAttribute('normal',new THREE.Float32BufferAttribute(D['n'+k],3));if(D['u'+k])g.setAttribute('uv',new THREE.Float32BufferAttribute(D['u'+k],2));S.add(new THREE.Mesh(g,m))};
const M=mode=='flat'?new THREE.MeshBasicMaterial({map:t,side:2}):mode=='tex'?new THREE.MeshStandardMaterial({map:t,roughness:.8,side:2}):new THREE.MeshStandardMaterial({color:0xaaaaaa,roughness:.75,side:2});mk(0,M);mk(1,new THREE.MeshStandardMaterial({color:mode=='gray'||mode=='wire'?0x888888:0x8a6a45,roughness:.9,side:2}));
if(mode=='wire'){S.children.slice().forEach(o=>{const m=new THREE.Mesh(o.geometry,new THREE.MeshBasicMaterial({color:0x111111,wireframe:true}));m.scale.setScalar(1.0005);S.add(m)})}
S.add(new THREE.HemisphereLight(0xffffff,0x777777,1.4*(R.useLegacyLights===false?1:.7)));const L=new THREE.DirectionalLight(0xffffff,1.1);S.add(L);
for(const a of A){const q=a*Math.PI/180,C=new THREE.OrthographicCamera(-h,h,h,-h,1,900);C.up.set(0,0,1);const d=[Math.sin(q),-Math.cos(q)],r=[Math.cos(q),Math.sin(q)];const X=cx*r[0],Y=cx*r[1];C.position.set(X+d[0]*400,Y+d[1]*400,cz);C.lookAt(X,Y,cz);L.position.set(d[0]*200+r[0]*120,d[1]*200+r[1]*120,cz+220);R.render(S,C);const i=new Image();i.src=R.domElement.toDataURL();await i.decode();document.body.append(i)}},[D,T,mode,+cx,+cz,+h,w,A.map(Number)]);
await p.screenshot({path:out});await b.close()})();
