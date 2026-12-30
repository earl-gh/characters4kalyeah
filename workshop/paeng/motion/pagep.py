"""Paeng's page: the page of hero 4 with his model, his class and his sheets. python3 pagep.py"""
import shutil
P='/home/user/characters4kalyeah/characters/C04_Jopay/polish/'
for f in('core.js','narda.js','armpit.js','tone.js','round.js','slipper.js','berry.js','three.min.js','p.png','pouch.png','pouch_n.png','s.png','sn.png','clips_nf.js','berry0.json','berry1.json','berry_c.png','berry_e.png','berry_i.png','berry_n.png'):shutil.copy(P+f,'site/'+f)
s=open(P+'film.html').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
R('<script src="jopay.js"></script>','<script src="paeng.js"></script>');R("fetch('jopay.json')","fetch('paeng.json')");R("new JopayHero(N).fine('jop')","new PaengHero(N).fine('pae')")
i=s.index("{const c=new Float32Array(Sk.n*3).fill(1),q=");j=s.index("{const c=new Float32Array(Sk.n).fill(1);for(const[i,v]of N.inside");s=s[:i]+s[j:]
R("hn=await tx('hn.png',0)","hn=await tx('hn.png',0),hr=await tx('hr.png',0)");R(",bg=await tx('bag.png',1)","");R("mt(hc,{normalMap:hn,roughness:.62}),mt(bg,{roughness:.86,vertexColors:true})","mt(hc,{normalMap:hn,roughnessMap:hr,roughness:1})")
# the cap of stubble is skin like the face: the hair rules of the page do not count for it
i=s.index("ms[4].onBeforeCompile=");j=s.index("ms[0].onBeforeCompile=",i);s=s[:i]+s[j:]
R("(z-54)/4","(z-48)/4")
open('site/film.html','w').write(s);shutil.copy('paeng.js','site/paeng.js')
# cloth: his own two entries, the rest is the file of hero 2, whose shorts have the same sewn hem
d=open('/home/user/characters4kalyeah/characters/C02_Jumong/polish/drape.js').read();a="const SET={\n";assert d.count(a)==1
d=d.replace(a,a+"""  // Paeng: a loose sando and light sport shorts with a sewn hem
  pae:[{p:'shorts',z0:66,z1:46.6,N:5,A:.7,ax:s=>[s*12.9,2.5],legs:1,un:[],grip:.8,gap:.45,leg:[8.6,5.9,.45],cmp:.96,even:3,bend:.42,f:[1.1,4.2],top:0,lvl:2,hem:54,zs:68,mx:2.8,ex:1.02},
       {p:'tank',ease:[98,123,10],z0:82.6,z1:75.2,N:9,A:1.0,ax:()=>[0,2.],un:['shorts'],gap:.6,deep:9,over:'shorts',leg:[8.6,5.7,1.1],cmp:.985,even:3,f:[2.3,.7],top:0,lvl:2,zs:85.6,mx:4,ex:1.04}],
""")
open('site/drape.js','w').write(d)
