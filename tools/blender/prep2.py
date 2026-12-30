import cv2,numpy as np,json,sys
from scipy import ndimage,sparse
from scipy.sparse.linalg import spsolve
S=sys.argv[1]; T=f'{S}/bl/tex/'; big=lambda i: cv2.imread(f'{S}/refs/big/{i}.jpg')
def quad(im,p,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(p),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_AREA)
def fit(im,w): return cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
up=lambda im,a=1.1,b=6: cv2.convertScaleAbs(im,alpha=a,beta=b)
which=sys.argv[2:] or ['tower','mandvi','shiva','museum']
if 'tower' in which:
    im=big(75218950); k=im.shape[1]/1280; c=lambda x0,y0,x1,y1: im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].copy()
    parts={'g':c(392,1430,828,1838),'l2':c(412,1008,816,1372),'l3':c(476,722,744,950),'l3s':c(690,760,748,940),'bal':c(462,574,772,712),'clock':c(464,432,772,572),'corn':c(400,962,820,1000),'kiosk':c(560,210,690,395),'dome':c(520,160,720,235)}
    # the shop sign on the door becomes brick again
    g=parts['g']; h,w=g.shape[:2]; b=cv2.resize(c(705,1600,832,1700),(int(300*k),int(128*k))); y,x=int(33*k),int(68*k); g[y:y+b.shape[0],x:x+b.shape[1]]=b; d=cv2.resize(c(528,1690,688,1760),(int(166*k),int(78*k))); y,x=int(168*k),int(134*k); g[y:y+d.shape[0],x:x+d.shape[1]]=d
    A=np.zeros((2048,1024,3),np.uint8); A[:]=(90,110,140); at={}; y=0; x=0; row=0
    for n,(W,H) in {'g':(512,512),'l2':(512,512),'l3':(512,512),'clock':(512,300),'bal':(512,240),'corn':(512,64),'l3s':(128,400),'kiosk':(256,400),'dome':(512,200)}.items():
        if x+W>1024: x=0; y+=row; row=0
        A[y:y+H,x:x+W]=cv2.resize(up(parts[n]),(W,H),interpolation=cv2.INTER_AREA); e=2; at[n]=[(x+e)/1024,1-(y+H-e)/2048,(x+W-e)/1024,1-(y+e)/2048]; x+=W; row=max(row,H)
    cv2.imwrite(T+'tower.png',A); json.dump(at,open(f'{S}/bl/tower.json','w'))
if 'mandvi' in which:
    im=big(78888716); r=im[1205:2160]; half=np.hstack([r[:,1228:2212],r[:,1500:1684]]); cv2.imwrite(T+'mandvi_wall.png',fit(up(half,1.04,4),1024)); A=np.full((1024,1024,3),235,np.uint8)
    for (x0,y0,x1,y1),(X,Y,W,H) in {(712,938,1812,1206):(0,0,1024,300),(916,612,1622,886):(0,300,1024,400),(1150,402,1414,558):(0,700,512,300),(2255,1190,2535,1330):(512,700,512,130),(2262,1500,2530,2150):(512,830,512,194)}.items(): A[Y:Y+H,X:X+W]=cv2.resize(up(im[y0:y1,x0:x1],1.04,4),(W,H),interpolation=cv2.INTER_AREA)
    cv2.imwrite(T+'mandvi_top.png',A)
if 'shiva' in which:
    im=big(28472887); lum=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int); f=im.shape[1]/3000 if im.shape[1]!=2560 else 1
    x0,x1,y0,y1=1470,1930,205,1752; c=lum[y0:y1,x0:x1]; hh=hsv[y0:y1,x0:x1]; m=(c<158); gr=(hh[...,0]>28)&(hh[...,0]<75)&(hh[...,1]>70)&(c>70); yy,xx=np.mgrid[y0:y1,x0:x1]
    m&=~(gr&(yy>1480)); m&=~((yy>1500)&((xx<1590)|(xx>1890))); m&=~((yy>1735)&((xx<1600)|(xx>1885))); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); m=(lab==1+np.argmax(st[1:,4])).astype(np.uint8); m=ndimage.binary_fill_holes(m[:, :]) if False else m; m=cv2.medianBlur(m*255,5)>127
    q=4; sm=m[::q,::q]; sm=np.pad(sm,1); H,W=sm.shape; idx=-np.ones(sm.shape,int); idx[sm]=np.arange(sm.sum()); N=sm.sum(); I,J=np.nonzero(sm); rows=[];cols=[];val=[]
    for di,dj in((0,1),(0,-1),(1,0),(-1,0)):
        t=idx[I+di,J+dj]; ok=t>=0; rows.append(np.nonzero(ok)[0]); cols.append(t[ok]); val.append(-np.ones(ok.sum()))
    A=sparse.csr_matrix((np.r_[np.full(N,4.0),np.concatenate(val)],(np.r_[np.arange(N),np.concatenate(rows)],np.r_[np.arange(N),np.concatenate(cols)])),shape=(N,N)); z=spsolve(A.tocsc(),np.ones(N)); D=np.zeros(sm.shape); D[sm]=np.sqrt(np.maximum(z,0)*2.2)*q
    det=cv2.GaussianBlur(c,(0,0),3)-cv2.GaussianBlur(c,(0,0),26); det=np.pad(det[::q,::q],1)*0.16; D=np.where(sm,D+np.clip(det,-9,9)*np.clip(D/20,0,1),0)
    np.savez_compressed(f'{S}/bl/shiva.npz',D=D.astype(np.float32),M=sm,q=q)
    g=cv2.createCLAHE(3.2,(6,10)).apply(np.clip(c*1.25,0,255).astype(np.uint8)).astype(np.float32)/255; g=np.where(m,g,0); inn=cv2.erode(m.astype(np.uint8),np.ones((9,9))); _,lb=cv2.distanceTransformWithLabels(1-inn,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(inn); lk=np.zeros(lb.max()+1,np.float32); lk[lb[ys,xs]]=g[ys,xs]; g=np.where(inn>0,g,lk[lb]); g=np.clip((g-.05)/.75,0,1)[...,None]; lo=np.array([38,78,112.]); hi=np.array([112,196,248.]); col=lo*(1-g)+hi*g; cv2.imwrite(T+'shiva.png',cv2.resize(col.astype(np.uint8),None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC))
    cv2.imwrite(T+'plinth.png',cv2.resize(up(im[1815:1992,1532:1836]),(512,300))); cv2.imwrite(T+'plinth2.png',cv2.resize(up(im[2002:2205,1476:1930]),(768,344))); cv2.imwrite(f'{S}/bl/dbg.jpg',np.hstack([(m[...,None]*im[y0:y1,x0:x1]).astype(np.uint8),col.astype(np.uint8),np.repeat(np.clip(cv2.resize(D.astype(np.float32),(x1-x0,y1-y0))*2.2,0,255)[...,None],3,2).astype(np.uint8)]))
if 'museum' in which:
    im=big(65468771); k=im.shape[1]/1280; Q=lambda p,w,h: quad(im,[[a*k,b*k] for a,b in p],w,h); A=np.zeros((2048,2048,3),np.uint8); at={}
    L={'ground':([(200,600),(468,570),(470,738),(203,734)],0,0,1024,512),'band':([(208,533),(476,490),(478,560),(207,594)],1024,0,1024,256),'dormer':([(407,378),(456,370),(456,465),(407,472)],1024,256,300,512),'low':([(612,582),(702,576),(702,702),(612,706)],0,512,512,512),'tile':([(612,402),(702,386),(703,552),(612,566)],512,512,512,768),'high':([(572,303),(702,260),(703,368),(576,393)],0,1024,512,384),'side':([(780,600),(930,640),(930,722),(780,735)],1024,1024,1024,400),'arch':([(1090,555),(1262,548),(1268,762),(1100,752)],0,1408,640,640),'gable':([(445,235),(560,205),(560,330),(445,345)],1324,256,512,512)}
    for n,(p,x,y,w,h) in L.items(): A[y:y+h,x:x+w]=up(Q(p,w,h),1.12,4); at[n]=[(x+3)/2048,1-(y+h-3)/2048,(x+w-3)/2048,1-(y+3)/2048]
    cv2.imwrite(T+'museum.png',A); json.dump(at,open(f'{S}/bl/museum.json','w'))
if 'nyayw' in which:
    im=cv2.imread(f'{S}/refs/img/112396859.jpg'); Q=lambda p,w,h: quad(im,[[(a-580)/1.09375,(b-973)/1.09375] for a,b in p],w,h); A=np.zeros((1024,1024,3),np.uint8)
    A[:512]=up(Q([(602,1290),(864,1222),(864,1412),(602,1400)],1024,512),1.08,6); A[512:,:512]=up(Q([(872,1222),(1083,1277),(1083,1410),(872,1412)],512,512),1.08,6); A[512:,512:]=up(Q([(1690,1222),(1800,1250),(1800,1395),(1690,1405)],512,512),1.08,6); cv2.imwrite(T+'nyay_wing.png',A)
if 'kirti' in which:
    f=T+'kirti.png'; a=cv2.imread(f).astype(int); b,g,r=a[...,0],a[...,1],a[...,2]; m=(b-r>12)&((a.sum(2))>240); a[m]=(52,58,66); cv2.imwrite(f,a.astype(np.uint8))
