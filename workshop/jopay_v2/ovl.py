# sheet and model on top of each other. ovl.py mesh.json[,tex] out.png [mode]   window 32 cm, 40 dots a cm
import sys,subprocess;from PIL import Image,ImageDraw,ImageFilter,ImageChops
m,t=(sys.argv[1].split(',')+['-'])[:2];mode=sys.argv[3] if len(sys.argv)>3 else 'g'
import os
W=1280;cz=152.;subprocess.run(['node','still.js',m,t,'/tmp/claude-0/s/724529703347/scratchpad/ov_.png',f'{mode}:0:0:0:0:{cz}:32'],env=dict(os.environ,FOV='3',PX=str(W),COL='1'),check=True)
a=Image.open('/tmp/claude-0/s/724529703347/scratchpad/ov_.png').convert('RGB');K=15.1;sh=Image.open('/home/user/characters4kalyeah/sheets/C4 Jopay.jpg').convert('RGB')
cx,cy=547,570+(156.3-cz)*K;h=16*K;s=sh.crop((round(cx-h),round(cy-h),round(cx+h),round(cy+h))).resize((W,W),3)
if __name__=='__main__':
    e=a.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>16 else 0);o=s.copy();o.paste((0,255,255),(0,0),e);c=Image.new('RGB',(W*3,W));c.paste(s,(0,0));c.paste(o,(W,0));c.paste(Image.blend(a,s,.5),(W*2,0));c.save(sys.argv[2])
