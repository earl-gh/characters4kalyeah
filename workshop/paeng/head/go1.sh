python3 headp.py && node view.js h2.png 700 4 h2.json 0,0,0,0,150,46 45,0,0,0,150,46 90,0,0,0,150,46 180,0,0,0,150,46 0,0,0,-12,139,16 0,0,6,-10,149,12 0,0,6,-10,149,12,w 0,0,0,-12,139,16,w && python3 -c "
from PIL import Image;Image.open('h2.png').resize((2000,1000)).save('h2s.png')"
