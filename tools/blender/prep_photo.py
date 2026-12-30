# prep_photo.py S id name x0 y0 x1 y1 ground bad.json: sky is found by its blue, painted out; outline and texture are saved
import cv2,numpy as np,json,sys,os
S,i,name=sys.argv[1:4]; x0,y0,x1,y1=[int(v) for v in sys.argv[4:8]]; bad=json.loads(sys.argv[8]); out=int(sys.argv[9]); f=f'{S}/refs/big/{i}.jpg'; f=f if os.path.exists(f) else f'{S}/refs/img/{i}.jpg'
im=cv2.imread(f); k=im.shape[1]/1280; im=im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]; h,w=im.shape[:2]; b,g,r=[im[...,q].astype(int) for q in range(3)]
b1=cv2.GaussianBlur((b-r).astype(np.float32),(0,0),1.2); lum=(r+g+b)/3; skyish=((b1>14)&(lum>105))|((lum>225)&(b1>2)); lim=int(h*float(sys.argv[10])); skyish[lim:]=False
s=cv2.morphologyEx(skyish.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(s,connectivity=4); sky=np.zeros((h,w),bool)
for q in range(1,n):
    if st[q,1]<=2 and st[q,4]>200: sky|=lab==q
build=cv2.morphologyEx((~sky).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(build,connectivity=8); build=lab==1+np.argmax(st[1:,4]); sky=~build
m=np.zeros((h,w),np.uint8)
for a,c,d,e in bad: m[int((d-y0)*k):int((e-y0)*k),int((a-x0)*k):int((c-x0)*k)]=1
clean=cv2.inpaint(im,m,5,cv2.INPAINT_TELEA) if bad else im
inner=cv2.erode((~sky).astype(np.uint8),np.ones((7,7),np.uint8)); _,lb=cv2.distanceTransformWithLabels(1-inner,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(inner); look=np.zeros((lb.max()+1,3),np.uint8); look[lb[ys,xs]]=cv2.medianBlur(clean,7)[ys,xs]; fill=cv2.GaussianBlur(look[lb],(0,0),3); e=cv2.GaussianBlur(inner.astype(np.float32),(3,3),0)[...,None]; o=(clean*e+fill*(1-e)).astype(np.uint8); o=cv2.convertScaleAbs(o,alpha=1.08,beta=6)
W=min(out,w*2); cv2.imwrite(f'{S}/bl/tex/{name}.png',cv2.resize(o,(W,int(W*h/w)),interpolation=cv2.INTER_AREA if W<w else cv2.INTER_CUBIC))
top=[int(np.argmax(~sky[:,x])) if (~sky[:,x]).any() else h-1 for x in range(w)]; json.dump(dict(k=k,ox=x0,oy=y0,w=w,h=h,rows=[[int(v) for v in np.nonzero(np.diff(np.r_[0,(~sky[y]).astype(int),0]))[0]] for y in range(h)],top=top),open(f'{S}/bl/{name}.json','w'))
d=im.copy(); d[sky]=(255,0,255); d=np.hstack([d,o]); cv2.imwrite(f'{S}/bl/dbg_{name}.jpg',cv2.resize(d,(1400,int(1400*d.shape[0]/d.shape[1]))))
