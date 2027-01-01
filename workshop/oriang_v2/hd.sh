python3 heado.py 2>/dev/null | tail -1; python3 -c "
import numpy as np,pickle
h=np.load('headj.npz',allow_pickle=True);b=np.char.startswith(h['tag'],'ball');pickle.dump(h['V'][~b],open('hd.pkl','wb'))"
python3 headpaint.py;FOV=3 PX=760 COL=3 node still.js hp.json head_c.png t/pf_o.png g:90:0:0:-9:127:20 g:62:0:0:-9:127:20 g:30:0:0:-3:127:22
