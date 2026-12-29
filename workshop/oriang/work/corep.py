# one optional number for the shared motion: num.fr opens the elbow of the slingshot arm all the time while the hero moves. Heroes without it do not change
s=open('site/core.js').read();a="""if(e_)o[0]=Math.max(4,"""
if 'num.fr' not in s:
    assert s.count(a)==1;s=s.replace(a,"""const r_=q=='l'&&this.K.sl&&this.K.sl.num&&this.K.sl.num.fr;if(r_)o[0]=Math.max(4,o[0]-r_*mvE*(1-(this.sh?sm(cl(this.sh.wl||0,0,1)):0)));"""+a);open('site/core.js','w').write(s)
