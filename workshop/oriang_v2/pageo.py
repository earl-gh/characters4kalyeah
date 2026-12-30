"""Oriang's page: the shared motion page with her model, her class, her hair and a second cloth sheet"""
import shutil
from PIL import Image
J='/home/user/characters4kalyeah/workshop/jopay_v2/';P='/home/user/characters4kalyeah/characters/C03_Inggo/polish/'
for f in('core.js','narda.js','armpit.js','tone.js','berry.js','three.min.js','p.png','pouch.png','pouch_n.png','s.png','sn.png','clips_nf.js','berry0.json','berry1.json','berry_c.png','berry_e.png','berry_i.png','berry_n.png'):shutil.copy(P+f,'site/'+f)
s=open('../nrd/site/film.html').read()
def R(a,b):
    global s
    assert s.count(a)>=1,a[:90];s=s.replace(a,b)
R('<script src="narda.js"></script>','<script src="narda.js"></script><script src="tone.js"></script><script src="armpit.js"></script><script src="oriang.js"></script><script src="round.js"></script>');R("fetch('narda.json')","fetch('oriang.json')");R("new NardaHero(N).fine('nar')","new OriangHero(N)");R("Sk.DP.grp.forEach","N.grp.forEach")
i=s.index("ms=[mt(a,{normalMap:n");j=s.index("const FU=",i);s=s[:i]+"ms=[mt(a,{normalMap:n,roughnessMap:rr,roughness:1}),mt(p),mt(po,{normalMap:pon,roughness:.92}),mt(sl,{normalMap:sn,roughness:.72}),mt(hc,{normalMap:hn,roughness:.62}),mt(a2,{normalMap:n2,roughnessMap:r2,roughness:1})];"+s[j:]
R("rr=await tx('r.png',0)","rr=await tx('r.png',0),a2=await tx('a2.png',1),n2=await tx('n2.png',0),r2=await tx('r2.png',0)")
R('<script src="drape.js"></script>','');R('ms[9]','ms[4]');R("of['lens','glass','tips','pads']","of[]");R("vec3(.13,.095,.075)","vec3(.10,.022,.022)");R("(z-34)/6","(z-40)/4")
R('geo=new T3.BufferGeometry();','geo=window.geo=new T3.BufferGeometry();')
R("mesh=window.nm=new T3.Mesh(geo,ms);","mesh=window.nm=(Tone.apply(T3,geo,N,ms),new T3.Mesh(geo,ms));{const f0=window.foldsOn,at=armpitShade(T3,geo,Sk,ms[0]);window.foldsOn=()=>{f0();at()}}")
R("mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;S.add(mesh)","if(!location.search.includes('flat'))roundOut(T3,geo,Sk,N);mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;S.add(mesh)")
R('ms[0].onBeforeCompile=','ms[0].vertexColors=true;ms[0].onBeforeCompile=')
R('ms=[mt(a,',"_fl=(()=>{const L=T3.ShaderLib.physical,c=T3.ShaderChunk.normal_fragment_begin,d=c.replace('gl_FrontFacing','( gl_FrontFacing || dot( normalize( vNormal ), normalize( vViewPosition ) ) > - 0.3 )');if(d==c||!L.fragmentShader.includes('#include <normal_fragment_begin>'))throw Error('shader');L.fragmentShader=L.fragmentShader.replace('#include <normal_fragment_begin>',d)})(),ms=[mt(a,")
open('site/film.html','w').write(s);shutil.copy('round.js','site/round.js')
FL=Image.FLIP_TOP_BOTTOM
import numpy as _n
_h=_n.asarray(Image.open('ha_c.png').convert('RGB')).astype(float);_l=_h.max(2);_k=_n.clip((_h[...,0]-_h[...,2])/(_l+1)*2.2-.6,0,1);_t=_n.where(_l<118,118-(118-_l)*.5,_l);_t=_l+(_t-_l)*_k;_q=_h*(_t/_n.maximum(_l,1))[...,None];_w=(_k*_n.clip((118-_l)/60,0,1)*.5)[...,None];_q=_q*(1-_w)+_t[...,None]*_n.array([1,.46,.19])*_w   # hollows between copper locks stay copper, never black
Image.fromarray(_q.clip(0,255).astype(_n.uint8)).transpose(FL).save('site/h.png');Image.open('ha_n.png').convert('RGB').transpose(FL).save('site/hn.png')
