from PIL import Image
o=Image.new('RGB',(3000,1000))
for i,n in enumerate(('f9','f13','f18')):o.paste(Image.open(f't/{n}.png').convert('RGB').crop((60,0,1220,1160)).resize((1000,1000)),(i*1000,0))
o.resize((2400,800)).save('t/bk.png')
