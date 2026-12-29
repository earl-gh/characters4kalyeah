"""the page of Oriang from the page of hero 3: own hero file, own list of materials, no glasses, no second cloth net"""
import shutil,sys
P='__REPO__/characters/'
for f in('berry.js','three.min.js','p.png','pouch.png','pouch_n.png','s.png','sn.png','clips_nf.js','berry0.json','berry1.json','berry_c.png','berry_e.png','berry_i.png','berry_n.png','core.js','tone.js','narda.js','armpit.js'):shutil.copy(P+('C01_Narda' if f in('core.js','tone.js') else 'C03_Inggo')+'/polish/'+f,'site/'+f)
s=open(P+'C03_Inggo/polish/film.html').read()
def R(a,b):
    global s
    assert s.count(a)>=1,a[:90];s=s.replace(a,b)
def cut(a,b,n=''):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+n+s[j:]
R('<script src="drape.js"></script>','');R('<script src="inggo.js"></script><script src="glass.js"></script><script src="goggles.js"></script>','<script src="oriang.js"></script>');R("fetch('inggo.json')","fetch('oriang.json')");R("new InggoHero(N).fine('ing')","new OriangHero(N).fine()")
s=s.replace('Sk.DP.T','Sk.T').replace('Sk.DP.grp','N.grp')
i=s.index("ms=[mt(a,{normalMap:n");j=s.index("const FU=",i);s=s[:i]+"wc=await tx('wa.png',1),wn=await tx('wn.png',0),wr=await tx('wr.png',0),bc=await tw_('b.png',1),bn=await tw_('bn.png',0),br=await tw_('br.png',0),ms=[mt(a,{normalMap:n,roughnessMap:rr,roughness:1}),mt(wc,{normalMap:wn,roughnessMap:wr,roughness:1}),mt(p),mt(po,{normalMap:pon,roughness:.92}),mt(sl,{normalMap:sn,roughness:.72}),mt(hc,{normalMap:hn,roughnessMap:hro,roughness:1}),mt(bc,{normalMap:bn,roughnessMap:br,roughness:1})];wc.anisotropy=wn.anisotropy=8;"+s[j:]
cut("{const wT=await Promise.all(","if(!/nofold/");cut("{const W=ms[ms.length-1]","window.foldsOn=()=>");R('ms[4].onBeforeCompile','ms[5].onBeforeCompile');R("vec3(.075,.045,.03)","vec3(.15,.075,.05)")
i=s.index("{const lb=new Float32Array(Sk.n);");j=s.index("geo.setAttribute('uv',",i)
s=s[:i]+"{const lb=window.LB=new Float32Array(Sk.n),V=Sk.V0||Sk.V,q=x=>{x=Math.min(Math.max(x,0),1);return x*x*(3-2*x)},A=Sk.D.H[Sk.ix.upperarm_l],B=Sk.D.H[Sk.ix.lowerarm_l],L=Math.hypot(B[0]-A[0],B[1]-A[1],B[2]-A[2]);for(let i=0;i<Sk.n;i++){const p=N.part[i],x=V[i*3],y=V[i*3+1],z=V[i*3+2];if(p=='leg')lb[i]=q((z-25)/3);else if(p=='hips')lb[i]=1;else if(p=='chest')lb[i]=.6*q((113.5-z)/2.5+q((Math.abs(x)-9)/4));else if(p=='arm_l'||p=='arm_r'){const t=((Math.abs(x)-A[0])*(B[0]-A[0])+(y-A[1])*(B[1]-A[1])+(z-A[2])*(B[2]-A[2]))/L;lb[i]=.6*q((L-3.2-t)/3)}}geo.setAttribute('lb',new T3.BufferAttribute(lb,1))}"+s[j:]
R("{vec4 q=projectionMatrix*(mvPosition-vec4(0.,0.,14.*lb*smoothstep(8.,20.,position.z-lF),0.));gl_Position.z=q.z/q.w*gl_Position.w;}","{vec4 q=projectionMatrix*(mvPosition-vec4(0.,0.,14.*lb,0.));gl_Position.z=q.z/q.w*gl_Position.w;}")
R("geo.setAttribute('ns',","for(let i=0;i<Sk.n;i++)if(LB[i]>.05)a[i]=1;geo.setAttribute('ns',")
cut("{const I=Array.from(geo.index.array)","for(const nq of[");R("==='x'","==='x'") if "==='x'" in s else None
for a,b in(('c','h'),('n','hn'),('r','hr')):shutil.copy('hair/h_%s.png'%a,'site/%s.png'%b)
for a,b in(('c','b'),('n','bn'),('r','br')):shutil.copy('../../bag/prop_%s.png'%a,'site/%s.png'%b)
s=s.replace('Inggo','Oriang')
open('site/film.html','w').write(s);shutil.copy('oriang.js','site/oriang.js')
import subprocess;subprocess.run(['python3','corep.py'],check=True)
