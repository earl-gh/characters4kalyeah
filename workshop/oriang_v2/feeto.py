# toes are found on the rest pose: tips are the local far points along the foot. Painted nails sit on top of each toe
for q,s_ in(('l',1),('r',-1)):
    m=np.where(is_('leg','leg_cap')&(V[:,0]*s_>0)&(V[:,2]<9))[0];v=V[m];red[m]=0
    f0,b0=H['foot_'+q],H['ball_'+q];d=nz((b0-f0)*[1,1,0]);sd=np.array([-d[1],d[0],0])*s_;x=(v-b0)@d;y=(v-b0)@sd
    k=sm((x-1.5)/3.)[:,None];C[m]=C[m]*(1-k*np.array([0,.06,.07]));h_=np.exp(-(((v[:,2]-2.5)/3)**2+((x+13.)/3)**2));C[m]*=1-h_[:,None]*np.array([0,.05,.06])
    pale=sm((-nr[m,2]-.4)/.4)[:,None];C[m]*=1+pale*np.array([.08,.10,.12])
    for yc,tip,hl,hw in((-4.0,9.72,.72,.86),(-1.72,9.12,.46,.50),(.32,9.02,.44,.47),(2.2,7.95,.40,.44),(4.1,6.55,.36,.40)):
        tan=.0 if yc<2 else -.35;yy=(y-yc);xx=x-(tip-hl-.32)+tan*0;top=sm((nr[m,2]-.05)/.3)*sm((v[:,2]-.7)/.4);kk=(np.abs(yy/hw)**2.5+np.abs(xx/hl)**2.5)**(1/2.5);ds=(1-kk)*hw;on_=top*(kk<2);na=(sm(ds/.10+.5)*on_)[:,None];ri=np.exp(-((ds+.05)/.06)**2)*on_;fre=sm((xx-hl+.12)/.1)[:,None]
        ca=np.array([176,120,96.])*(1-fre)+np.array([194,160,140.])*fre;C[m]=C[m]*(1-na)+ca*na;hh[m]+=.03*na[:,0]-.05*ri*(1-na[:,0]*.5);C[m]*=(1-.16*ri*(1-na[:,0]))[:,None];RO[m]=RO[m]*(1-na[:,0])+.38*na[:,0]
