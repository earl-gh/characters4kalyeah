import shutil
for f in('core.js','narda.js','drape.js','berry.js','three.min.js','p.png','pouch.png','pouch_n.png','s.png','sn.png','clips_nf.js','berry0.json','berry1.json','berry_c.png','berry_e.png','berry_i.png','berry_n.png'):shutil.copy(('../nrd/site/' if not(f=='clips_nf.js' or f.startswith('berry') and f!='berry.js') else '../jum/site/')+f,'site/'+f)
s=open('../fin/nar/film.html').read();shutil.copy('../fin/ing/narda.js','site/narda.js')
for f in('core.js','tone.js'):shutil.copy('../fin/nar/'+f,'site/'+f)
shutil.copy('../fin/ing/armpit.js','site/armpit.js')
def R(a,b):
    global s
    assert s.count(a)>=1,a[:90];s=s.replace(a,b)
def cut(a,b,n=''):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+n+s[j:]
R('<script src="tone.js"></script>','<script src="tone.js"></script><script src="armpit.js"></script><script src="jopay.js"></script>');R("fetch('narda.json')","fetch('jopay.json')");R("new NardaHero(N).fine('nar')","new JopayHero(N).fine('jop')")
cut(",clo=await Promise.all(",",rr=await tx('r.png',0)");cut("{const wT=await Promise.all(","if(!/nofold/");cut("{const W=ms[ms.length-1]","window.foldsOn=()=>")
i=s.index("ms=[mt(a,{normalMap:n");j=s.index("const FU=",i);s=s[:i]+"bc=await tx('b.png',1),bn=await tx('bn.png',0),br=await tx('br.png',0),ms=[mt(a,{normalMap:n,roughnessMap:rr,roughness:1}),mt(p),mt(po,{normalMap:pon,roughness:.92}),mt(sl,{normalMap:sn,roughness:.72}),mt(hc,{normalMap:hn,roughnessMap:hro,roughness:1}),mt(bc,{normalMap:bn,roughnessMap:br,roughness:1,vertexColors:true,alphaTest:.1,side:T3.FrontSide})];"+s[j:]
R('ms[9]','ms[4]');R("of['lens','glass','tips','pads']","of[]");R("vec3(.13,.095,.075)","vec3(.05,.047,.046)");R("(z-34)/6","(z-43)/4")
R("geo.setIndex(new T3.BufferAttribute(Sk.DP.T,1))","{const f=new Float32Array(Uint8Array.from(atob(N.fur),c=>c.charCodeAt(0)).buffer),c=new Float32Array(Sk.n*4).fill(1);c.set(f,N.cb.o*4);geo.setAttribute('color',new T3.BufferAttribute(c,4));Sk.FURN=[N.cb.o,f]}geo.setIndex(new T3.BufferAttribute(Sk.DP.T,1))");R("geo.setAttribute('ns',","for(let i=0;i<Sk.FURN[1].length/4;i++)if(Sk.FURN[1][i*4+3]<50&&Sk.FURN[1][i*4+3]!=1)a[Sk.FURN[0]+i]=1;geo.setAttribute('ns',")
R('for(const nq of[','{const f0=window.foldsOn,at=armpitShade(T3,geo,Sk,ms[0]);window.foldsOn=()=>{f0();at()}}for(const nq of[');R('geo=new T3.BufferGeometry();','geo=window.geo=new T3.BufferGeometry();');R("hc=await tx('h.png',1),hn=await tx('hn.png',0)","tw_=async(u,c)=>{const t=await tx(u,c);t.flipY=false;t.anisotropy=8;t.needsUpdate=true;return t},hc=await tw_('h.png',1),hn=await tw_('hn.png',0),hro=await tw_('hr.png',0)") if 'tw_=' not in s else None
for a_,b_ in(('c','h'),('n','hn'),('r','hr')):shutil.copy('hair/%s.png'%a_,'site/%s.png'%b_)
open('site/film.html','w').write(s)
for f in('drape.js','jopay.js'):shutil.copy(f,'site/'+f)

s=open('site/core.js').read();a='c=j==2?X(v[21],0,8)';assert s.count(a)==1;s=s.replace(a,'c=D.stiff?0:j==2?X(v[21],0,8)');a='((this.sh.s==5?1:0)-(this.fE||0))';assert s.count(a)==1;open('site/core.js','w').write(s.replace(a,'((this.sh.s==5?1:this.K.sl.num.fj||0)-(this.fE||0))'))      # her palm is one stiff plate; her guard elbow stays more open on the move, so the slingshot keeps off the face (num.fl degrees, num.fj how much of it)
# the loose shirt is light: it lifts the berry pouch only a little (JopaySet.pc degrees), the rest of the way the pouch presses the shirt
s=open('site/narda.js').read()
def Q(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
Q("tryp=(x,y,w)=>{const u=x*o[0]","tryp=(x,y,w,sh)=>{const u=x*o[0]");Q("d=an-b+.18/r/D3;if(d>need)need=d}","d_=an-b+.18/r/D3,cp=G.cap||99,d=sh&&d_>cp*.5?cp*.5+cp*.5*(1-Math.exp((cp*.5-d_)/(cp*.5))):d_;if(d>need)need=d}")
Q("pos[i*3+2]-c[2]);for(let e=0;e<g.q.length;e+=3)","pos[i*3+2]-c[2],D.part[i]=='tank');for(let e=0;e<g.q.length;e+=3)");Q("(pos[a+2]+pos[b+2]+pos[d+2])/3-c[2])}","(pos[a+2]+pos[b+2]+pos[d+2])/3-c[2],D.part[g.q[e]]=='tank')}")
open('site/narda.js','w').write(s)
