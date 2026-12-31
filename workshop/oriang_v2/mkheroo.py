"""makes oriang.js: bones, hands, blink, brows and slingshot come from the shared hero, the hair code of the first hero at Oriang's heights, her own skirt, shirt and bag"""
N=open('../nrd/site/narda.js').read().split('\n')
h0=next(i for i,l in enumerate(N) if l.startswith('class Hair{'));h1=next(i for i,l in enumerate(N) if l.startswith('const mixv3'));hair='\n'.join(N[h0:h1])
def H_(x,y,n=1):
    global hair
    assert hair.count(x)==n,(hair.count(x),x);hair=hair.replace(x,y)
H_("D.part[i]=='shirt'","D.part[i]=='tank'");H_("z>86&&z<119&&(y>1||z>108&&y>-5)&&Math.abs(x)<22","z>90&&z<118&&(y>1||z>103&&y>-6)&&Math.abs(x)<22");H_("V[i*3+2]<121","V[i*3+2]<127");H_("(121-V[i*3+2])/5","(127-V[i*3+2])/5")
# her hair is one closed form: top side and underside of a lock belong together, a shoulder pushes both, so the underside never comes out on top
H_("for(const[,o]of l.slice(0,2))this.hE.push([i,o])});","""for(const[,o]of l.slice(0,2))this.hE.push([i,o])});
      {const N0=hero.N0;this.op=rep.map((r,i)=>{if(r!=i)return-1;const c=ck(P_[i]),a=hv[i]*3;let bd=5,bo=-1;for(let x=-2;x<3;x++)for(let y=-2;y<3;y++)for(let z=-2;z<3;z++)for(const o of cell.get([c[0]+x,c[1]+y,c[2]+z].join())||[]){const b=hv[o]*3,h=N0[a]*N0[b]+N0[a+1]*N0[b+1]+N0[a+2]*N0[b+2];if(h>-.25)continue;const v=sub(P_[o],P_[i]),d=len(v);if(v[0]*N0[a]+v[1]*N0[a+1]+v[2]*N0[a+2]>-.5*d)continue;if(d<bd){bd=d;bo=o}}return bo})}""")
H_("G[a*3+k]+=(G2[a*3+k]/hc[a]-G[a*3+k])*.6}","""G[a*3+k]+=(G2[a*3+k]/hc[a]-G[a*3+k])*.6;
      if(s!=SKT.hsm-3)continue;const op=this.op;G2.set(G);for(let a=0;a<n;a++){const o=op[a];if(o<0)continue;const i=a*3,j=o*3,A=G2[i]**2+G2[i+1]**2+G2[i+2]**2,B=G2[j]**2+G2[j+1]**2+G2[j+2]**2;if(B>A)for(let k=0;k<3;k++)G[i+k]+=(G2[j+k]-G[i+k])*.85}}""")
# only the outer face of the shirt carries hair. The lining looks inward and pulled the locks together over the neck
H_("if(D.part[i]=='tank'&&hero.src[i]>=0)","if(D.part[i]=='tank'&&hero.src[i]>=0&&hero.src[i]-D.of.tank[0]<D.nt)")
o="""// Oriang on the motion code. Written by mkheroo.py. Bones, hands, blink, brows and the slingshot come from the shared hero
(function(G){
const {I,add,sub,mul,mv,mm,tr,nz,len,cross,rot,sm,cl,D2,dot,swing,slerp,spr,wrap,angv,mix}=G.KidMath,PH=G.NardaHero,SKT=Object.assign({},G.NardaSkirt,{hth:.9,hgn:1,hsm:36}),C8=['f','fl','l','bl','b','br','r','fr'];
const dec=(s,A)=>{const b=typeof atob=='function'?Uint8Array.from(atob(s),c=>c.charCodeAt(0)):new Uint8Array(Buffer.from(s,'base64'));return new A(b.buffer,b.byteOffset,b.byteLength/A.BYTES_PER_ELEMENT)};
const rod=(u,a)=>{const c=Math.cos(a),s=Math.sin(a),k=1-c,[x,y,z]=u;return[c+x*x*k,x*y*k-z*s,x*z*k+y*s,y*x*k+z*s,c+y*y*k,y*z*k-x*s,z*x*k-y*s,z*y*k+x*s,c+z*z*k]};
const OT={chin:3};
"""+open('skirto.js').read()+hair+'\n'+open('body_o.js').read().replace('//BAG\n',open('bago.js').read())+"\nObject.assign(G,{OriangHero:Oriang,OriangSet:OT,OriangCloth:ST});\n})(typeof window!='undefined'?window:globalThis);\n"
open('site/oriang.js','w').write(o)
