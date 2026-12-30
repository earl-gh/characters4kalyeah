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
i=s.index('  // the pants under the shirt never look out through it');j=s.index('  cloth(){const D=this.D,dt=');s=s[:i]+s[j:]      # the cloth code itself lays the shirt over the shorts
R('  hems(w){super.hems(w);this.hide();this.pockets()}\n','');R(';this.swing(dt)}','}');R('Object.assign(G,{InggoHero:Inggo,InggoSet:JT,RibbonSet:RT});','Object.assign(G,{PaengHero:Paeng,PaengSet:JT});');R('class Inggo extends PH','class Paeng extends PH')
s='// Paeng on the motion code. Bones, hands, blink, brows and the slingshot come from the shared hero; the sando and the sport shorts are his own. Written by mkhero.py\n'+s[s.index('\n')+1:]
s=s.replace('1004','D.nt');R("edge(T){const V0=this.V0||this.V,{pos}=this;","edge(T){const V0=this.V0||this.V,{pos}=this,D=this.D;")
R('V[i*3+2]<92||V[i*3+2]>125','V[i*3+2]<99||V[i*3+2]>134')
R("const q=z<81?sm(cl((81-z)/9,0,1)):z>84.5?.35*sm(cl((z-84.5)/6,0,1))*(1-sm(cl((z-106)/8,0,1))):0","const q=z<83.5?sm(cl((83.5-z)/8.6,0,1)):z>87?.35*sm(cl((z-87)/6,0,1))*(1-sm(cl((z-113)/8,0,1))):0")
R("near(T,(x,y,z)=>z<80,S.of.filter(i=>V0[i*3+2]>58","near(T,(x,y,z)=>z<82.5,S.of.filter(i=>V0[i*3+2]>59");R("near(S,(x,y,z)=>z<66,own('leg',(x,y,z)=>z>38)","near(S,(x,y,z)=>z<66,own('leg',(x,y,z)=>z>34)")
R("z>98&&x>14.6","z>105&&x>16.8");R("z>98&&x<-14.6","z>105&&x<-16.8");R("Math.abs(T.p0[i*3])>5.5&&T.p0[i*3+2]>98","Math.abs(T.p0[i*3])>6.3&&T.p0[i*3+2]>105");R("V0[i*3+2]>100)","V0[i*3+2]>107)");R("z<126.5&&z>119","z<136&&z>127.5")
R("if(z<81.4&&y<-8)C.rope","if(z<83.8&&y<-9)C.rope");R("sm(cl((81.4-z)/1.5,0,1))","sm(cl((83.8-z)/1.5,0,1))")
R("(c.p0[j+2]-109)/6","(c.p0[j+2]-117)/6");R("72.6","75.3",2);R("pz:78.5","pz:80.9");R("S.p0[i*3+2]>77.5","S.p0[i*3+2]>79.9")
R("z>100?1-sm(cl((Math.abs(x)-14.3)/1.5,0,1))","z>107?1-sm(cl((Math.abs(x)-16.5)/1.6,0,1))")
R("wz:8,w0:5,w1:7","wz:8.6,w0:5.4,w1:7.5");R("const nk=p=='head'?","const nk=p=='head'||p=='chest'?");R("chin:4","chin:2")
open('paeng.js','w').write(s);print(len(s),[l for l in ('ribbon','pocket','RT.','near3') if l in s])
