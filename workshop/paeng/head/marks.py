"""silhouette of every part of the face: sheet against model. green = both, red = only the sheet, blue = only the model. python3 marks.py out.png"""
import sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import sil2,trace_f as T
sil2.LIT=0;im,pid=sil2.ren();sh=sil2.sheet();K=36.3
def win(a,x0,x1,z0,z1):return a[round(750-(z1-147)*K):round(750-(z0-147)*K),round(750+x0*K):round(750+x1*K)]
D={}
def cmp_(n,P,w,f,closed=True,wd=.1):
    a=win(im.astype(float),*w);b=f(a);s=T.mask(P,*w,K,closed,wd)[:b.shape[0],:b.shape[1]]>.5;b=b[:s.shape[0],:s.shape[1]]
    def edge(p,q):e=p^nd.binary_erosion(p);d=nd.distance_transform_edt(~(q^nd.binary_erosion(q)));return d[e]/K
    e=np.r_[edge(s,b),edge(b,s)] if s.any() and b.any() else np.array([9.]);D[n]=(w,s,b);print(f'{n:10} overlap {(s&b).sum()/max((s|b).sum(),1):.2f}   edge off, mean {e.mean():.2f} cm, worst twentieth {np.percentile(e,95):.2f} cm');return
lum=lambda a:a@[.3,.6,.1];rg=lambda a:a[...,0]/np.maximum(a[...,1],1);sat=lambda a:(a.max(2)-a.min(2))/np.maximum(a.max(2),1);G=lambda a,s=1.2:nd.gaussian_filter(a,(s,s,0))
def biggest(m,n=1):
    l,k=nd.label(m);
    if k<=n:return m
    s=nd.sum(m,l,range(1,k+1));return np.isin(l,1+np.argsort(s)[::-1][:n])
teeth=lambda a:nd.binary_opening((rg(a)<1.2)&(lum(a)>75),iterations=2)
head=np.isin(pid,[1,2]);S=nd.gaussian_filter(sh.astype(float),(1.5,1.5,0));hs=((S.max(2)-S.min(2))/S.max(2)>.16)|(S.mean(2)<150);hs=nd.binary_fill_holes(nd.binary_opening(hs,iterations=3))
yy=147-(np.arange(1500)-750)/K;ok=(yy>134.2)&(yy<166.5);s=hs&ok[:,None];b=head&ok[:,None];e=lambda p,q:nd.distance_transform_edt(~(q^nd.binary_erosion(q)))[(p^nd.binary_erosion(p))&((yy>134.4)&(yy<166.3))[:,None]]/K
q=np.r_[e(s,b),e(b,s)];print(f'{"outline":10} overlap {(s&b).sum()/(s|b).sum():.2f}   edge off, mean {q.mean():.2f} cm, worst twentieth {np.percentile(q,95):.2f} cm');D['outline']=((-20.4,20.4,126.6,167.4),win(s,-20.4,20.4,126.6,167.4),win(b,-20.4,20.4,126.6,167.4))
dark=lambda k,s_=1.6,ref=72:(lambda a:(lambda L:L<np.percentile(L,ref)*k)(lum(G(a,s_))))
cmp_('hair',np.r_[T.HAIR_R[::-1],T.HAIR_L[1:],[[13.2,166.4],[-13.2,166.4]]],(-13.1,13.1,149.2,166),lambda a:nd.binary_opening(biggest(nd.binary_fill_holes(nd.gaussian_filter((lum(a)<92).astype(float),5)>.10)),iterations=3)&((np.linspace(166,149.2,a.shape[0])[:,None]>np.interp(np.abs(np.linspace(-13.1,13.1,a.shape[1])),[0,10.4,11.3,13.1],[157,157,148,148])[None])))
cmp_('brow R',T.BROW_R,(-11.8,-2.2,150.2,155.2),lambda a:biggest(nd.binary_fill_holes(dark(.80,2.6)(a))));cmp_('brow L',T.BROW_L,(2.1,12,151.2,155.6),lambda a:biggest(nd.binary_fill_holes(dark(.80,2.6)(a))))
eye=lambda a:nd.binary_opening(nd.binary_fill_holes(biggest(nd.binary_opening((lum(a)<92)|(sat(a)<.30),np.ones((2,2)),iterations=2))),np.ones((3,3)),iterations=4)      # single hairs of the lashes are left out
cmp_('eye R',T.EYE_R,(-10.8,-2.8,146.8,150.35),eye);cmp_('eye L',T.EYE_L,(2.8,10.8,146.8,150.35),eye)
wh=lambda a:nd.binary_opening((sat(a)<.30)&(lum(a)>78),iterations=1)
def nohl(a):m=wh(a);l,k=nd.label(m);c=np.linspace(0,1,a.shape[1]);return np.isin(l,[i for i in range(1,k+1) if a[l==i].mean()<200])
cmp_('white R',T.WHITE[:2],(-9.6,-3,147.2,149.8),nohl);cmp_('white L',T.WHITE[2:],(3,9.6,147.2,149.8),nohl)
line=lambda a:(lambda L:(nd.gaussian_filter(L,9)-nd.gaussian_filter(L,2)>7)&(L>58))(lum(a))
cmp_('nostrils',T.NOSTRIL,(-3.2,3.4,141.6,143.6),dark(.62,1.5,80))
cmp_('lips',T.LIPS,(-7,7,134.3,141.4),lambda a:nd.binary_fill_holes(biggest((rg(G(a))>1.50)|(lum(a)<50)|teeth(a))))
cmp_('mouth open',T.OPEN,(-7,7,134.3,141.4),lambda a:nd.binary_opening(nd.binary_fill_holes(biggest((rg(a)>1.95)|(lum(a)<50)|nd.binary_dilation(teeth(a),iterations=2))),iterations=2))
cmp_('teeth',T.TEETH,(-6,6,136,140.2),teeth)
for sd,n in((1,'ear in R'),(-1,'ear in L')):cmp_(n,T.EAR_IN*[sd,1],((-18.2,-12.9) if sd==1 else (12.9,18.2))+(142.5,151),lambda a:nd.binary_opening((rg(G(a,2))>1.60)&(lum(a)<112),iterations=2))
# picture
o=Image.new('RGB',(2100,2700),(245,)*3);d=ImageDraw.Draw(o)
def lay(names,w,box):
    x0,x1,z0,z1=w;c=np.repeat(lum(win(sh.astype(float),*w))[...,None]*.45+140,3,2);H,W_=c.shape[:2];h=win(im.astype(float),*w).copy()
    for n in names:
        (a0,a1,b0,b1),s,b=D[n];ox,oy=round((a0-x0)*K),round((z1-b1)*K)
        for m,co in((s&b,(70,175,80)),(s&~b,(230,40,35)),(b&~s,(35,80,235))):
            i,j=np.where(m);i=i+oy;j=j+ox;k=(i>=0)&(j>=0)&(i<H)&(j<W_);c[i[k],j[k]]=np.array(co)*(.85 if co[0]!=70 else .6)+c[i[k],j[k]]*(.15 if co[0]!=70 else .4)
    im_=Image.fromarray(np.clip(c,0,255).astype(np.uint8));k=min((box[2])/im_.width,box[3]/im_.height);im_=im_.resize((int(im_.width*k),int(im_.height*k)),Image.LANCZOS);o.paste(im_,(box[0],box[1]))
P=[n for n in D if n not in('outline','mouth open','white R','white L')]
lay(['outline'],(-19.5,19.5,133.5,167.5),(0,0,1040,930));lay(P,(-19.5,19.5,133.5,167.5),(1060,0,1040,930))
lay(['eye R'],(-12,-2,146,155.4),(0,950,520,500));lay(['eye L'],(2,12,146,155.4),(530,950,520,500));lay(['white R','brow R'],(-12,-2,146,155.4),(1060,950,520,500));lay(['white L','brow L'],(2,12,146,155.4),(1580,950,520,500))
lay(['lips','nostrils'],(-7.5,7.5,134,146),(0,1470,1040,840));lay(['teeth'],(-7.5,7.5,134,146),(1060,1470,1040,840));lay(['mouth open'],(-7.5,7.5,134,141.5),(0,2320,740,380));lay(['ear in R'],(-19,-12,139.5,152),(760,2320,300,380));lay(['ear in L'],(12,19,139.5,152),(1070,2320,300,380))
d.text((1400,2350),'green: sheet and model agree\nred: only on the sheet\nblue: only on the model',fill=(0,0,0),font_size=34);o.save(sys.argv[1])
