"""makes oriang.js: bones, hands, blink, brows and slingshot come from the shared hero, the hair code of the first hero at Oriang's heights, her own skirt, shirt and bag"""
N=open('../nrd/site/narda.js').read().split('\n')
h0=next(i for i,l in enumerate(N) if l.startswith('class Hair{'));h1=next(i for i,l in enumerate(N) if l.startswith('const mixv3'));hair='\n'.join(N[h0:h1])
def H_(x,y,n=1):
    global hair
    assert hair.count(x)==n,(hair.count(x),x);hair=hair.replace(x,y)
H_("D.part[i]=='shirt'","D.part[i]=='tank'");H_("z>86&&z<119&&(y>1||z>108&&y>-5)&&Math.abs(x)<22","z>90&&z<118&&(y>1||z>103&&y>-6)&&Math.abs(x)<22");H_("V[i*3+2]<121","V[i*3+2]<127");H_("(121-V[i*3+2])/5","(127-V[i*3+2])/5")
o="""// Oriang on the motion code. Written by mkheroo.py. Bones, hands, blink, brows and the slingshot come from the shared hero
(function(G){
const {I,add,sub,mul,mv,mm,tr,nz,len,cross,rot,sm,cl,D2,dot,swing,slerp,spr,wrap,angv,mix}=G.KidMath,PH=G.NardaHero,SKT=G.NardaSkirt,C8=['f','fl','l','bl','b','br','r','fr'];
const dec=(s,A)=>{const b=typeof atob=='function'?Uint8Array.from(atob(s),c=>c.charCodeAt(0)):new Uint8Array(Buffer.from(s,'base64'));return new A(b.buffer,b.byteOffset,b.byteLength/A.BYTES_PER_ELEMENT)};
const rod=(u,a)=>{const c=Math.cos(a),s=Math.sin(a),k=1-c,[x,y,z]=u;return[c+x*x*k,x*y*k-z*s,x*z*k+y*s,y*x*k+z*s,c+y*y*k,y*z*k-x*s,z*x*k-y*s,z*y*k+x*s,c+z*z*k]};
const OT={chin:0};
"""+open('skirto.js').read()+hair+'\n'+open('body_o.js').read().replace('//BAG\n',open('bago.js').read())+"\nObject.assign(G,{OriangHero:Oriang,OriangSet:OT,OriangCloth:ST});\n})(typeof window!='undefined'?window:globalThis);\n"
open('site/oriang.js','w').write(o)
