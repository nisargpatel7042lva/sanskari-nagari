# Cleans the palace photo for use as a texture, and measures its outline against the sky.
import cv2,numpy as np,json,sys
S=sys.argv[1]; im=cv2.imread(f'{S}/refs/big/27985003.jpg'); k=im.shape[1]/1280
x0,y0,x1,y1=[int(v*k) for v in (40,238,1220,668)]; im=im[y0:y1,x0:x1]; h,w=im.shape[:2]
b,g,r=[im[...,i].astype(int) for i in range(3)]; lum=(r+g+b)/3
warm=(r-b)>9; dark=lum<92; build=(warm|dark).astype(np.uint8)
build=cv2.morphologyEx(build,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(build,connectivity=8); build=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
# holes seen through windows count as building
ff=build.copy(); m=np.zeros((h+2,w+2),np.uint8); 
for x in range(0,w,20):
    if not ff[0,x]: cv2.floodFill(ff,m,(x,0),2)
sky=(ff==2)
def X(v): return int((v-40)*k)
def Y(v): return int((v-238)*k)
# lamp posts, bushes, people, fountain: painted out
bad=np.zeros((h,w),np.uint8)
for a,b2,c,d in [(359,364,545,668),(345,386,541,553),(851,856,545,668),(830,880,541,554),(640,662,655,668),(608,626,648,668),(1006,1042,622,668)]: bad[Y(c):Y(d),X(a):X(b2)]=1
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); green=((hsv[...,0]>28)&(hsv[...,0]<95)&(hsv[...,1]>60)); green[:Y(610)]=False; bad|=cv2.dilate(green.astype(np.uint8),np.ones((5,5),np.uint8))
clean=cv2.inpaint(im,bad,5,cv2.INPAINT_TELEA)
# sky takes the colour of the nearest stone, so that no blue shows on the edges
inner=cv2.erode((~sky).astype(np.uint8),np.ones((5,5),np.uint8)); _,lb=cv2.distanceTransformWithLabels(1-inner,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(inner); look=np.zeros((lb.max()+1,3),np.uint8); look[lb[ys,xs]]=clean[ys,xs]; out=np.where(inner[...,None]>0,clean,look[lb])
out=cv2.convertScaleAbs(out,alpha=1.12,beta=8); cv2.imwrite(f'{S}/bl/tex/palace.png',cv2.resize(out,(2048,int(2048*h/w)),interpolation=cv2.INTER_AREA))
top=[int(np.argmax(~sky[:,x])) for x in range(w)]; json.dump(dict(k=k,ox=40,oy=238,w=w,h=h,rows=[[int(v) for v in np.nonzero(np.diff(np.r_[0,(~sky[y]).astype(int),0]))[0]] for y in range(h)],top=top),open(f'{S}/bl/palace.json','w'))
dbg=im.copy(); dbg[sky]=(255,0,255); cv2.imwrite(f'{S}/bl/dbg.jpg',np.vstack([dbg,out]))
# edges: wider and calmer; and a normal map from the shading
inner=cv2.erode((~sky).astype(np.uint8),np.ones((9,9),np.uint8)); _,lb=cv2.distanceTransformWithLabels(1-inner,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(inner); look=np.zeros((lb.max()+1,3),np.uint8); look[lb[ys,xs]]=cv2.medianBlur(clean,7)[ys,xs]; fill=cv2.GaussianBlur(look[lb],(0,0),4); edge=cv2.GaussianBlur(inner.astype(np.float32),(3,3),0)[...,None]; out=(clean*edge+fill*(1-edge)).astype(np.uint8); out=cv2.convertScaleAbs(out,alpha=1.14,beta=10); out=cv2.resize(out,(2400,int(2400*h/w)),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{S}/bl/tex/palace.png',out)
def normal(img,f,k=1.6):
    g=cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)/255,(0,0),1.2); g=g-cv2.GaussianBlur(g,(0,0),24); x=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)*k; y=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)*k; n=np.dstack([np.ones_like(x),y,-x]); n/=np.linalg.norm(n,axis=2,keepdims=True); cv2.imwrite(f,((n*.5+.5)*255).astype(np.uint8))
normal(cv2.resize(out,(1200,int(1200*h/w)),interpolation=cv2.INTER_AREA),f'{S}/bl/tex/palace_n.png')
