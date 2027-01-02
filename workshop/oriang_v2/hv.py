import subprocess,os
from PIL import Image
E=dict(os.environ,FOV='3',PX='1280',COL='1')
V=[('f0','0:0:0:0:132:42'),('f9','90:0:0:0:132:42'),('f18','180:0:0:0:132:42'),('f45','45:5:0:0:132:42'),('f27','270:0:0:0:132:42'),('f13','135:8:0:0:132:42')]
P=[subprocess.Popen(['node','still.js','hs2.json','hs2.png',f't/{n}.png','t:'+v],env=dict(E,SUN='1.1')) for n,v in V];[p.wait() for p in P]
K=19.8;S=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');h=21*K;cy=537+(132.75-132)*K
fs=S.transform((1280,1280),0,(2*h/1280,0,542.5-h,0,2*h/1280,cy-h),3);I=lambda n:Image.open(f't/{n}.png').convert('RGB')
o=Image.new('RGB',(5120,2560));[o.paste(q,(i%4*1280,i//4*1280)) for i,q in enumerate((fs,I('f0'),Image.blend(fs,I('f0'),.5),I('f45'),I('f9'),I('f27'),I('f18'),I('f13')))];o.resize((2560,1280)).save('t/ov1.png')
