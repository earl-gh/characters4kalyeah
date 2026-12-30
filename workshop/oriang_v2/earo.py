"""form of the ear: rim, groove, inner fold, bowl. h(y,z) in cm (minus: deeper) and shade(y,z) 0..1 dark. y,z after the shift of heado"""
import numpy as np
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
LOB=np.array([-4.35,126.2]);A=np.array([-1.5,134.6])-LOB;L=np.linalg.norm(A);A=A/L;B=np.array([A[1],-A[0]])      # up along the ear, and to the back
def uv(y,z):
    p=np.stack([y-LOB[0],z-LOB[1]],-1);return p@B,(p@A)/L
BK=lambda v:np.interp(v,[0,.1,.25,.45,.65,.8,.92,1.],[.5,.95,1.35,1.75,2.0,1.95,1.45,.4]);FR=lambda v:np.interp(v,[0,.1,.25,.45,.65,.8,.92,1.],[-.7,-1.1,-1.35,-1.5,-1.6,-1.6,-1.3,-.4])
def parts(y,z):
    u,v=uv(y,z);m=(BK(v)+FR(v))/2;w=(BK(v)-FR(v))/2;a_,b_=BK(v)-u,(1.0-v)*L*.95;e=-np.log(np.exp(-1.6*a_)+np.exp(-1.6*b_))/1.6+.12      # cm from the rim, seen from the back and the top
    g=lambda c,s:np.exp(-((e-c)/s)**2);on=sm((v-.22)/.14)*sm((u-FR(v)-.1)/.5)
    rim=g(.12,.32)*sm((v-.15)/.15);groove=g(.72,.24)*on*sm((v-.30)/.15);fold=g(1.22,.28)*on*sm((v-.3)/.15)*(1-.6*sm((v-.72)/.1))
    bowl=np.exp(-(((u+.10)/.88)**2+((v-.45)*L/1.45)**2)**1.6);cym=.55*np.exp(-(((u+.25)/.75)**2+((v-.70)*L/.6)**2)**1.5)
    trag=np.exp(-(((u+1.25)/.42)**2+((v-.42)*L/.7)**2));return rim,groove,fold,bowl,cym,trag
def h(y,z):r,g,f,b,c,t=parts(y,z);return .10*r-.16*g+.12*f-.62*b-.25*c+.16*t
def shade(y,z):r,g,f,b,c,t=parts(y,z);return np.clip(.55*g+.85*b+.5*c-.35*f-.5*t,0,1),np.clip(.6*r+.5*f+.35*t,0,1)
