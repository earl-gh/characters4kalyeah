"""the same picture in less time, for Jopay only: near points are found in a box grid and no longer by looking at every point. python3 speed.py, last step of pagek.py. Proof: node same.js"""
import re
def load(p):return open('site/'+p).read()
GR="""  // points in boxes: only the boxes near a place are looked at
  const Near=G.Near=G.Near||class{
    build(ix,P,cs,n=ix.length){this.P=P;this.cs=cs;let a=1e9,b=1e9,c=1e9,A=-1e9,B=-1e9,C=-1e9;for(let i=0;i<n;i++){const j=ix[i]*3,x=P[j],y=P[j+1],z=P[j+2];if(x<a)a=x;if(x>A)A=x;if(y<b)b=y;if(y>B)B=y;if(z<c)c=z;if(z>C)C=z}
      const X=this.X=n?Math.floor((A-a)/cs)+1:0,Y=this.Y=n?Math.floor((B-b)/cs)+1:0,Z=this.Z=n?Math.floor((C-c)/cs)+1:0,m=X*Y*Z;this.a=a;this.b=b;this.c=c;if(!this.s||this.s.length<m+1)this.s=new Int32Array(m*2+1);const s=this.s;s.fill(0,0,m+1);if(!this.k||this.k.length<n){this.k=new Int32Array(n+64);this.o=new Int32Array(n+64);this.out=new Int32Array(n+64)}const k=this.k,o=this.o;
      for(let i=0;i<n;i++){const j=ix[i]*3,q=(Math.floor((P[j+2]-c)/cs)*Y+Math.floor((P[j+1]-b)/cs))*X+Math.floor((P[j]-a)/cs);k[i]=q;s[q+1]++}for(let q=0;q<m;q++)s[q+1]+=s[q];for(let i=0;i<n;i++)o[s[k[i]]++]=ix[i];for(let q=m;q>0;q--)s[q]=s[q-1];s[0]=0;return this}
    // all points of the boxes that a ball of radius r touches, as numbers in this.out
    get(x,y,z,r){const{X,Y,Z,cs,s,o,out}=this;let n=0;const x0=Math.max(Math.floor((x-r-this.a)/cs),0),x1=Math.min(Math.floor((x+r-this.a)/cs),X-1),y0=Math.max(Math.floor((y-r-this.b)/cs),0),y1=Math.min(Math.floor((y+r-this.b)/cs),Y-1),z0=Math.max(Math.floor((z-r-this.c)/cs),0),z1=Math.min(Math.floor((z+r-this.c)/cs),Z-1);if(x1<x0)return 0;for(let w=z0;w<=z1;w++)for(let v=y0;v<=y1;v++){const q=(w*Y+v)*X;for(let e=s[q+x0],f=s[q+x1+1];e<f;e++)out[n++]=o[e]}return n}
  };
"""
def cut(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:70]);return s.replace(a,b)
# ---- drape.js
s=load('drape.js');s=cut(s,"const s_=L=>L.s.gap*.6;",GR+"const s_=L=>L.s.gap*.6;")
# the plane under a cloth point
a=s.index("  planes(a,U,gap){");b=s.index("\n",a)
s=s[:a]+"""  planes(a,U,gap){const pos=U.p,nor=U.n,{x,tn,pl,m,n}=a,g=U.g||(U.g=new Near().build(Int32Array.from({length:pos.length/3},(q,i)=>i),pos,2.5));if(!this.e_||this.e_.length<pos.length)this.e_=new Float64Array(pos.length+64);const E=this.e_,c=g.out;
    for(let i=0;i<n;i++){const o=i*4;pl[o+3]=-1e9;if(!m[i])continue;const j=i*3,X=x[j],Y=x[j+1],Z=x[j+2],tx=tn[j],ty=tn[j+1],tz=tn[j+2];let b=1e9,k=0;
      for(const r of[2.5,8]){const q=g.get(X,Y,Z,r);b=1e9;for(let h=0;h<q;h++){const u=c[h]*3,dx=X-pos[u],dy=Y-pos[u+1],dz=Z-pos[u+2],e=dx*dx+dy*dy+dz*dz;if(e<b&&e<=64&&nor[u]*tx+nor[u+1]*ty+nor[u+2]*tz>=-.1)b=e}if(b<=r*r)break}if(b>64)continue;
      const w2=2/(b+1.2),lim=Math.min(64,b+2.3026*(b+1.2)),q=g.get(X,Y,Z,Math.sqrt(lim));let s=0,A=0,B=0,C=0;for(let h=0;h<q;h++){const u=c[h]*3,dx=X-pos[u],dy=Y-pos[u+1],dz=Z-pos[u+2],e=dx*dx+dy*dy+dz*dz;if(e>lim||nor[u]*tx+nor[u+1]*ty+nor[u+2]*tz<-.1)continue;const w=Math.exp(-(e-b)*w2);if(w<.01)continue;c[k]=c[h];E[k++]=w;s+=w;A+=w*nor[u];B+=w*nor[u+1];C+=w*nor[u+2]}
      const l=Math.sqrt(A*A+B*B+C*C)||1;pl[o]=A/l;pl[o+1]=B/l;pl[o+2]=C/l;let hh=0;for(let h=0;h<k;h++){const u=c[h]*3;hh+=E[h]*(pos[u]*pl[o]+pos[u+1]*pl[o+1]+pos[u+2]*pl[o+2])}pl[o+3]=hh/s+gap}}"""+s[b:]
# the hidden thigh under the shorts
a=s.index("      if(s.legs)for(const[i,tw]of this.th)");b=s.index("\n",a);l=s[a:b]
l=cut(l,"if(s.legs)for(","if(s.legs){if(!L.k86){L.k86=[];for(let k=0;k<m;k++)if(L.t[k]<=.86)L.k86.push(k);L.ng=new Near}const NG=L.ng.build(L.k86,x,2.5),C_=NG.out;for(")
l=cut(l,"let b=25,q=-1;for(let k=0;k<m;k++){if(L.t[k]>.86)continue;const e=k*3,","let b=25,q=-1;for(const r_ of[2.5,5]){const n_=NG.get(pos[j],pos[j+1],pos[j+2],r_);for(let k=0;k<n_;k++){const e=C_[k]*3,")
l=cut(l,"if(d<b&&nor[j]*N[e]","if((d<b||d==b&&e<q)&&nor[j]*N[e]");l=cut(l,"{b=d;q=e}}","{b=d;q=e}}if(b<=r_*r_&&q>=0)break}")+"}"
s=s[:a]+l+s[b:]
# lengths: a plain root is many times faster than Math.hypot
a=s.index("  norms(x,I,N)");t=s[a:];t=re.sub(r"Math\.hypot\((\w+(?:\[[^\]]+\])?),(\w+(?:\[[^\]]+\])?),(\w+(?:\[[^\]]+\])?)\)",r"Math.sqrt(\1*\1+\2*\2+\3*\3)",t);s=s[:a]+t
open('site/drape.js','w').write(s)
# ---- jopay.js
s=load('jopay.js');s=cut(s,"class Hair{",GR+"class Hair{")
a=s.index("  over(c,L,x){const tn=c.tn;");b=s.index("\n",a);l=s[a:b]
l=cut(l,"let any=0;for(const i of L.a){","let any=0;const g_=(L.ng||(L.ng=new Near)).build(L.b,pos,2.5),o_=g_.out,R_=Math.sqrt(L.r);for(const i of L.a){")
l=cut(l,"for(const q of L.b){const o=q*3,dx=px-pos[o];if(dx>12||dx<-12)continue;","for(const r_ of[2.5,R_]){const n_=g_.get(px,py,pz,r_);for(let q=0;q<n_;q++){const o=o_[q]*3,dx=px-pos[o];")
l=cut(l,">L.c){b=e;k=o}}if(k<0",">L.c){b=e;k=o}}if(k>=0&&b<=r_*r_)break}if(k<0")
l=cut(l,"for(const q of L.b){const o=q*3,dx=px-pos[o];if(dx>7||dx<-7)continue;","const n_=g_.get(px,py,pz,Math.sqrt(b*3+6));for(let q=0;q<n_;q++){const o=o_[q]*3,dx=px-pos[o];if(dx>7||dx<-7)continue;")
s=s[:a]+l+s[b:]
# the hem over the pants: look only along the way out
s=cut(s,"let m=0;\n          for(const k of H.so){","let m=0;\n          const n_=NG.get(p[0]+d[0]*5,p[1]+d[1]*5,p[2]+d[2]*5,Math.sqrt((JT.hx-5)**2+4));for(let q_=0;q_<n_;q_++){const k=NG.out[q_];")
s=cut(s,"N.D.fill(0);for(let i=0;i<N.of.length;i++){const w=N.w[i]*fk;","const NG=(H.ng||(H.ng=new Near)).build(H.so,pos,3);N.D.fill(0);for(let i=0;i<N.of.length;i++){const w=N.w[i]*fk;")
# strap and hair on the body: the same soft mean, near ones first, no lists
a=s.index("  over_(m,x,y,z,o,sf=.8){");b=s.index("\n",a)
s=s[:a]+"""  over_(m,x,y,z,o,sf=.8){const{pos}=this,cs=m.cs,cx=Math.floor(x/cs),cy=Math.floor(y/cs),cz=Math.floor(z/cs),P=m.P,I=this.oI||(this.oI=new Int32Array(8192)),R=this.oR||(this.oR=new Float64Array(8192));let B=1e9,n=0;for(let u=-1;u<2;u++)for(let v=-1;v<2;v++)for(let t=-1;t<2;t++){const l=m.get((cx+u)*73856093^(cy+v)*19349663^(cz+t)*83492791);if(l)for(let i=0;i<l.length;i++){const e=l[i]*3,a=x-pos[e],b=y-pos[e+1],c=z-pos[e+2],r=a*a+b*b+c*c;I[n]=e;R[n++]=r;if(r<B)B=r}}if(B>1e8)return 99;
    const nor=m.N;let s=0,h=0,a=0,b=0,c=0;const q=2/(B+sf),lim=B+3.9121/q;for(let i=0;i<n;i++){if(R[i]>lim)continue;const w=Math.exp(-(R[i]-B)*q);if(w<.02)continue;const e=I[i],n0=nor[e],n1=nor[e+1],n2=nor[e+2];s+=w;h+=w*((x-pos[e])*n0+(y-pos[e+1])*n1+(z-pos[e+2])*n2);a+=w*n0;b+=w*n1;c+=w*n2}const l=Math.sqrt(a*a+b*b+c*c)||1;o[0]=a/l;o[1]=b/l;o[2]=c/l;h/=s;if(h<-.8&&B-h*h>BS.lt+.12*h*h)return 99;return h}"""+s[b:]
s=cut(s,"l?l.push(i):m.set(h,[i])}m.cs=cs;return m}","l?l.push(i):m.set(h,[i])}m.cs=cs;const U=m.N=this.sN||(this.sN=new Float64Array(this.n*3)),nor=this.nor;for(const i of this.SK_){const e=i*3,q=1/(Math.sqrt(nor[e]*nor[e]+nor[e+1]*nor[e+1]+nor[e+2]*nor[e+2])||1);U[e]=nor[e]*q;U[e+1]=nor[e+1]*q;U[e+2]=nor[e+2]*q}return m}")
open('site/jopay.js','w').write(s)
