"""Paeng's class for the motion code, made from the class of hero 3. Same code, his own heights; no ribbons, no pockets, no goggles"""
import re
P='/home/user/characters4kalyeah/characters/C03_Inggo/polish/'
s=open(P+'inggo.js').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]);s=s.replace(a,b)
i=s.index('  // the back pockets are their own cloth');j=s.index('  // the pants under the shirt never look out through it');s=s[:i]+s[j:]
i=s.index('  // how far head, ear and neck reach out');j=s.index('}\n// nearest place on a triangle');s=s[:i]+s[j:]
i=s.index('// nearest place on a triangle');j=s.index('Object.assign(G,{InggoHero');s=s[:i]+s[j:]
i=s.index('// ribbons: steps');j=s.index('const JT=');s=s[:i]+s[j:]
i=s.index('  // the ribbons: two chains');j=s.index('  // he carries his chin');s=s[:i]+s[j:]
R('this.hide();this.pockets()','this.hide()')
# the front of the hem comes out softly, not from one line on
R('if(fk>.01){const N=H.t','if(PK.on&&fk>.01){const N=H.t');# at the rope the shirt always lies on top: the direction of the shorts does not count there, a lifted thigh pushes them up from below
# where the hip bends the shirt is hollow, and the straight faces of the shorts cut across the hollow: more room there
R("*nor[o+2]+1.0;","*nor[o+2]+1.0+PK.mg*fk0*sm(cl((V[o+2]-PK.m0)/2,0,1));")
# the shirt lies on a lifted thigh: a point of the shirt that is under the pants of the thigh comes up along them, the places around come along, down from the rope
R("this.bones(B,dt,gz);this.chin(dt)","this.bones(B,dt,gz);this.knee();this.chin(dt)")
# his legs are short and his body is round: a knee at the chest swings out round the line from hip to foot until it is free of the belly. The foot stays where it is
R("  cloth(){const D=this.D","""  pit(dt){if(!super.pit)return;super.pit(dt);const W=this.pitA;for(let i=2;i<W.length;i+=3)W[i]*=PK.cr}
  knee(){const X=this.ix,P=this.P,R=this.R,a=P[X.pelvis],b=P[X.spine_05],ab=sub(b,a),L=dot(ab,ab),fw=mv(R[X.spine_02],[0,-1,0]);this.kn={l:0,r:0};
    const gap=k=>{const t=cl(dot(sub(k,a),ab)/L,0,1),e=sub(k,add(a,mul(ab,t))),f=dot(e,fw),s=len(e);return s-(PK.kr+PK.kf*Math.max(0,f/(s||1)))};
    for(const q of'lr'){const h=P[X['thigh_'+q]],k=P[X['calf_'+q]],f=P[X['foot_'+q]],ax=nz(sub(f,h)),g0=gap(k);if(g0>=0)continue;const sd=mv(R[X.pelvis],[q=='l'?1:-1,0,0]);let best=0;for(const s of[1,-1]){const e=sub(add(h,mv(rot(ax,s*10),sub(k,h))),k);if(dot(e,sd)>0)best=s}
      let an=0;for(let i=2;i<=PK.km;i+=2){an=i;if(gap(add(h,mv(rot(ax,best*i),sub(k,h))))>=0)break}this.kn[q]=an;const Q=rot(ax,best*an);for(const m of['thigh_','thigh_twist_01_','thigh_twist_02_','calf_','calf_twist_01_','calf_twist_02_']){const i=X[m+q];P[i]=add(h,mv(Q,sub(P[i],h)));R[i]=mm(Q,R[i])}}}
  cloth(){const D=this.D""")
R("  cloth(){const D=this.D",'''  lift(H,fk,spread){const{pos,nor,V}=this,N=H.t,C=PK.lc,F=Math.floor,key=(a,b,c)=>((a+512)*1024+b+512)*1024+c+512;if(!H.up){H.up=H.s.of.map(o=>o[0]).filter(i=>V[i*3+2]<74&&V[i*3+2]>49&&V[i*3+1]<6);H.lw=N.of.map(o=>1-sm(cl((V[o[0]*3+2]-PK.t0)/PK.t1,0,1)))}
    const X=this.ix,fr={};for(const q of'lr'){const t=nz(sub(this.P[X['calf_'+q]],this.P[X['thigh_'+q]])),b=mv(this.R[X.pelvis],[0,-1,0]);let n=sub(b,mul(t,dot(b,t)));const u=mv(this.R[X.pelvis],[0,0,1]);n=add(n,mul(sub(u,mul(t,dot(u,t))),1.5));fr[q]=nz(n)}const G=new Map;for(const i of H.up){const fq=fr[V[i*3]>0?'l':'r'];if(nor[i*3]*fq[0]+nor[i*3+1]*fq[1]+nor[i*3+2]*fq[2]<PK.fr)continue;const e=key(F(pos[i*3]/C),F(pos[i*3+1]/C),F(pos[i*3+2]/C));if(G.has(e))G.get(e).push(i);else G.set(e,[i])}
    for(let r=0;r<PK.lift;r++){N.D.fill(0);let hit=0;for(let i=0;i<N.of.length;i++){if(H.lw[i]<.01)continue;const j=N.of[i][0]*3,x=pos[j],y=pos[j+1],z=pos[j+2],a=F(x/C),b=F(y/C),c=F(z/C);let d0=PK.lr,q=-1;for(let u=-1;u<2;u++)for(let v=-1;v<2;v++)for(let w=-1;w<2;w++){const l=G.get(key(a+u,b+v,c+w));if(l)for(const k of l){const e=k*3,d=(pos[e]-x)**2+(pos[e+1]-y)**2+(pos[e+2]-z)**2;if(d<d0){d0=d;q=e}}}
        if(q<0)continue;const g=PK.lg-((x-pos[q])*nor[q]+(y-pos[q+1])*nor[q+1]+(z-pos[q+2])*nor[q+2]);if(g<=0||g*g<d0*PK.lk-.5)continue;hit++;for(let e=0;e<3;e++)N.D[i*3+e]=nor[q+e]*g*H.lw[i]*fk}
      if(!hit)break;spread(N,4);for(let q=0;q<3;q++){N.E.set(N.D);for(let i=0;i<N.nb.length;i++){const l=N.nb[i];if(!l.length)continue;for(let c=0;c<3;c++){let a=0;for(const k of l)a+=N.E[k*3+c];N.D[i*3+c]=N.E[i*3+c]*.5+a/l.length*.5}}}
      N.of.forEach((o,i)=>{const g=H.lw[i];for(const k of o)for(let c=0;c<3;c++)pos[k*3+c]+=N.D[i*3+c]*g})}}
  cloth(){const D=this.D''')
R("if(d>0&&b<20){const ag=","if(d>0&&b<PK.b){const fk=fk0*(1-sm(cl((V[o+2]-PK.z0)/PK.z1,0,1))),ag=");R("Math.min(d,1+1.6*(1-fk)+1.2)","Math.min(d,1+PK.dp*(1-fk)+1.2)");R("const N=H.s;N.D.fill(0);","const lk=fk*(1-sm(cl((fx-PK.l0)/PK.l1,0,1)));if(PK.lift&&lk>.01)this.lift(H,lk,spread);const fk0=fk,N=H.s;N.D.fill(0);")
R("if(dot(q,fw)<1)continue;const x=","const fd=sm(cl((dot(q,fw)+PK.f0)/PK.f1,0,1));if(fd<.01)continue;const x=");R("N.D[i*3+c]=d[c]*m*w}","N.D[i*3+c]=d[c]*m*w*fd}")
R("isT(i)&&V[i*3+2]<83","isT(i)&&V[i*3+2]<85.4");R("isS(i)&&V[i*3+2]>61)","isS(i)&&V[i*3+2]>62.5)");R("-76.2)/2.2","-78.8)/2.2");R("V[i*3+2]>61.5","V[i*3+2]>63");R("V[i*3+2]<94&&V[i*3+2]>70","V[i*3+2]<98&&V[i*3+2]>72.5");R("z<72?70:30","z<80?PK.nl:40");R("(V[o+2]-72.8)/2","(V[o+2]-75.4)/2");R("*3+2]-68)/5","*3+2]-70)/5")
R("const DELT=","const PK={on:0,lc:4,fr:-2,lk:.3,cr:.5,kr:22,kf:5,km:50,l0:104,l1:12,lift:3,lr:25,lg:.7,t0:82,t1:3,mg:1.5,m0:76.5,nl:150,b:30,z0:78.5,z1:3,dp:3.4,w0:88,w1:22,f0:4,f1:9};const DELT=")
R(';this.swing(dt)}','}');R('Object.assign(G,{InggoHero:Inggo,InggoSet:JT,RibbonSet:RT});','Object.assign(G,{PaengHero:Paeng,PaengSet:JT,PaengPk:PK});');R('class Inggo extends PH','class Paeng extends PH')
s='// Paeng on the motion code. Bones, hands, blink, brows and the slingshot come from the shared hero; the sando and the sport shorts are his own. Written by mkhero.py\n'+s[s.index('\n')+1:]
s=s.replace('1004','D.nt');R("edge(T){const V0=this.V0||this.V,{pos}=this;","edge(T){const V0=this.V0||this.V,{pos}=this,D=this.D;")
R('V[i*3+2]<92||V[i*3+2]>125','V[i*3+2]<99||V[i*3+2]>134')
R("const q=z<81?sm(cl((81-z)/9,0,1)):z>84.5?.35*sm(cl((z-84.5)/6,0,1))*(1-sm(cl((z-106)/8,0,1))):0","const q=z<83.5?sm(cl((83.5-z)/8.6,0,1)):z>87?.35*sm(cl((z-87)/6,0,1))*(1-sm(cl((z-113)/8,0,1))):0")
R("near(T,(x,y,z)=>z<80,S.of.filter(i=>V0[i*3+2]>58","near(T,(x,y,z)=>z<82.5,S.of.filter(i=>V0[i*3+2]>59");R("near(S,(x,y,z)=>z<66,own('leg',(x,y,z)=>z>38)","near(S,(x,y,z)=>z<66,own('leg',(x,y,z)=>z>34)")
R("z>98&&x>14.6","z>105&&x>16.8");R("z>98&&x<-14.6","z>105&&x<-16.8");R("Math.abs(T.p0[i*3])>5.5&&T.p0[i*3+2]>98","Math.abs(T.p0[i*3])>6.3&&T.p0[i*3+2]>105");R("V0[i*3+2]>100)","V0[i*3+2]>107)");R("z<126.5&&z>119","z<136&&z>127.5")
R("if(z<81.4&&y<-8)C.rope","if(z<83.8&&y<-9)C.rope");R("sm(cl((81.4-z)/1.5,0,1))","sm(cl((83.8-z)/1.5,0,1))")
R("(c.p0[j+2]-109)/6","(c.p0[j+2]-117)/6");R("72.6","75.3",2);R("pz:78.5","pz:80.9");R("S.p0[i*3+2]>77.5","S.p0[i*3+2]>79.9")
R("z>100?1-sm(cl((Math.abs(x)-14.3)/1.5,0,1))","z>107?1-sm(cl((Math.abs(x)-16.5)/1.6,0,1))")
R("wz:8,w0:5,w1:7","wz:8.6,w0:5.4,w1:7.5");R("const nk=p=='head'?","const nk=p=='head'||p=='scalp'||p=='chest'?");R("['chest','arm_l','arm_r','head','hips']","['chest','arm_l','arm_r','head','scalp','hips']");# with the knee at the chest the thigh lies on the shirt: the hem does not swing out over it any more
R('if(f>fi[k])fi[k]=f}}','if(f>fi[k])fi[k]=f}}{const e=1-sm(cl((flx-PK.w0)/PK.w1,0,1));if(e<1)for(let k=0;k<NT;k++)fi[k]*=e}');R("chin:4","chin:2")
open('paeng.js','w').write(s);print(len(s),[l for l in ('ribbon','pocket','RT.','near3') if l in s])
