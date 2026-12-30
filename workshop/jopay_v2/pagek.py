"""Jopay's page: the shared motion page with her model, her class, her hair and bag materials. python3 pagek.py"""
import shutil,numpy as np
from PIL import Image
P='/home/user/characters4kalyeah/characters/C03_Inggo/polish/'
for f in('core.js','narda.js','armpit.js','tone.js','berry.js','three.min.js','p.png','pouch.png','pouch_n.png','s.png','sn.png','clips_nf.js','berry0.json','berry1.json','berry_c.png','berry_e.png','berry_i.png','berry_n.png'):shutil.copy(P+f,'site/'+f)
s=open('../nrd/site/film.html').read()
def R(a,b):
    global s
    assert s.count(a)>=1,a[:90];s=s.replace(a,b)
R('<script src="narda.js"></script>','<script src="narda.js"></script><script src="tone.js"></script><script src="armpit.js"></script><script src="jopay.js"></script>');R("fetch('narda.json')","fetch('jopay.json')");R("new NardaHero(N).fine('nar')","new JopayHero(N).fine('jop')")
i=s.index("ms=[mt(a,{normalMap:n");j=s.index("const FU=",i);s=s[:i]+"ms=[mt(a,{normalMap:n,roughnessMap:rr,roughness:1}),mt(p),mt(po,{normalMap:pon,roughness:.92}),mt(sl,{normalMap:sn,roughness:.72}),mt(hc,{normalMap:hn,roughness:.62}),mt(bg,{roughness:.86,vertexColors:true})];"+s[j:]
R("rr=await tx('r.png',0)","rr=await tx('r.png',0),bg=await tx('bag.png',1)")
R('ms[9]','ms[4]');R("of['lens','glass','tips','pads']","of[]");R("vec3(.13,.095,.075)","vec3(.03,.026,.025)");R("(z-34)/6","(z-54)/4")
R("if(N.shade){const c=new Float32Array(Sk.n*3).fill(1);","{const c=new Float32Array(Sk.n*3).fill(1),q=new Float32Array(Uint8Array.from(atob(N.cbc),c=>c.charCodeAt(0)).buffer);c.set(q,N.cb[0]*3);")
R("for(const[i,v]of N.shade)for(let k=0;k<3;k++)c[i*3+k]=v*(k?1:1.04);","")
R('geo=new T3.BufferGeometry();','geo=window.geo=new T3.BufferGeometry();')
# the soft light and the armpit of every finished hero
R("mesh=window.nm=new T3.Mesh(geo,ms);","mesh=window.nm=(Tone.apply(T3,geo,N,ms),new T3.Mesh(geo,ms));{const f0=window.foldsOn,at=armpitShade(T3,geo,Sk,ms[0]);window.foldsOn=()=>{f0();at()}}")
# round outlines, after all lists of the mesh are complete
R('<script src="jopay.js"></script>','<script src="jopay.js"></script><script src="round.js"></script>');R("mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;S.add(mesh)","if(!location.search.includes('flat'))roundOut(T3,geo,Sk,N);mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;S.add(mesh)")
R('<script src="round.js"></script>','<script src="round.js"></script><script src="slipper.js"></script>');R("if(!location.search.includes('flat'))roundOut","slipperFit(Sk,N);if(!location.search.includes('flat'))roundOut");shutil.copy('round.js','site/round.js');shutil.copy('slipper.js','site/slipper.js')
# along an outline the picture catches slivers of triangles seen from just behind. Their light was turned round, that made a dotted line under the chin. Only a surface really seen from inside is turned
R('ms=[mt(a,',"_fl=(()=>{const L=T3.ShaderLib.physical,c=T3.ShaderChunk.normal_fragment_begin,d=c.replace('gl_FrontFacing','( gl_FrontFacing || dot( normalize( vNormal ), normalize( vViewPosition ) ) > - 0.3 )');if(d==c||!L.fragmentShader.includes('#include <normal_fragment_begin>'))throw Error('shader');L.fragmentShader=L.fragmentShader.replace('#include <normal_fragment_begin>',d)})(),ms=[mt(a,")
open('site/film.html','w').write(s);shutil.copy('drape_j.js','site/drape.js');shutil.copy('jopay.js','site/jopay.js')
FL=Image.FLIP_TOP_BOTTOM
h=np.asarray(Image.open('h_a_c.png').convert('RGB')).astype(float);l=h.mean(2,keepdims=True);h=h*(np.minimum(l,30+(l-30)*.45)/np.maximum(l,1))*.90;Image.fromarray(h.clip(0,255).astype('u1')).resize((2048,2048),Image.LANCZOS).transpose(FL).save('site/h.png')
Image.open('h_a_n.png').convert('RGB').resize((2048,2048),Image.LANCZOS).transpose(FL).save('site/hn.png');Image.open('bagw/prop_c.png').convert('RGB').transpose(FL).save('site/bag.png')

import subprocess;subprocess.run(['python3','kneel.py'],check=True);subprocess.run(['python3','speed.py'],check=True)
