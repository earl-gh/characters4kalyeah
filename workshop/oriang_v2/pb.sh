# back and sides beside the sheet. bash pb.sh
(node facecam.js t/bk.png 180 0 42 1000)& (node facecam.js t/fw.png 0 0 42 1000)& (node facecam.js t/sd.png 90 0 42 1000)& (node facecam.js t/sd2.png -130 0 42 1000)& wait
python3 -c "
from PIL import Image
s=Image.open('/home/user/characters4kalyeah/sheets/C5 Oriang.jpg').convert('RGB');k=331/37.5;k2=19.8;o=Image.new('RGB',(3000,2000))
o.paste(s.resize((1000,1000),3,box=(2304.5-21*k,98+k,2304.5+21*k,98+43*k)),(0,0));o.paste(s.resize((1000,1000),3,box=(542.5-21*k2,537-18.25*k2,542.5+21*k2,537+23.75*k2)),(0,1000))
for i,n in enumerate(['bk','sd2','fw','sd']):o.paste(Image.open(f't/{n}.png').convert('RGB'),(1000+i%2*1000,i//2*1000))
o.save('t/pb.png')"
