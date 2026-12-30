"""sheet and model on top of each other. ovl.py mesh.json[,tex] out.png [mode] : sheet | sheet with model edges | half half. 40 dots a cm, window 32 cm"""
import sys,os,subprocess;from PIL import Image,ImageFilter
K=19.8;SX,SY=542.5,537.;SZ=132.75;CZ=129.;W=1280      # sheet dots a cm, middle, line of the irises
SH='/home/user/characters4kalyeah/sheets/C5 Oriang.jpg'
def sheet():h=16*K;cy=SY+(SZ-CZ)*K;return Image.open(SH).convert('RGB').transform((W,W),0,(2*h/W,0,SX-h,0,2*h/W,cy-h),3)
if __name__=='__main__':
    m,t=(sys.argv[1].split(',')+['-'])[:2];mode=sys.argv[3] if len(sys.argv)>3 else 'g';f='t/_ov.png'
    subprocess.run(['node','still.js',m,t,f,f'{mode}:0:0:0:0:{CZ}:32'],env=dict(os.environ,FOV='3',PX=str(W),COL='1'),check=True);a=Image.open(f).convert('RGB');s=sheet()
    e=a.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>16 else 0);o=s.copy();o.paste((0,255,255),(0,0),e);c=Image.new('RGB',(W*3,W));c.paste(a,(0,0));c.paste(o,(W,0));c.paste(Image.blend(a,s,.5),(W*2,0));c.save(sys.argv[2])
