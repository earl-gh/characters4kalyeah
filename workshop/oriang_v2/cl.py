from PIL import Image
I=lambda n,b:Image.open(f't/{n}.png').convert('RGB').crop(b).resize((1200,1200))
o=Image.new('RGB',(3600,1200));[o.paste(q,(i*1200,0)) for i,q in enumerate((I('f0',(240,100,1040,900)),I('f45',(140,100,940,900)),I('f9',(100,300,1100,1300))))];o.resize((2400,800)).save('t/cl.png')
