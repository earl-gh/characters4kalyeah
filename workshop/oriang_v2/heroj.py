"""gray still of a finished hero from its data file, only groups body: heroj.py hero.json out.json"""
import json,sys,base64,numpy as np
D=json.load(open(sys.argv[1]));print(list(D)[:60],[g[2] for g in D['grp']]);ar=lambda k,t:np.frombuffer(base64.b64decode(D[k]),t);T=ar('T','u2').reshape(-1,3) if len(ar('T','u2'))==sum(g[1] for g in D['grp']) else ar('T','u4').reshape(-1,3)
g=[x for x in D['grp'] if x[2]=='body'][0];o=dict(v=D['v'],nn=D['nn'],T=base64.b64encode(T[g[0]//3:(g[0]+g[1])//3].astype('u4').tobytes()).decode(),wide=1);json.dump(o,open(sys.argv[2],'w'));print(D['K']['H'][D['K']['names'].index('head')],D['S'] if 'S' in D else '')
