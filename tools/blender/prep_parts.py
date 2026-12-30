# Plaster and metal for ordinary buildings, in one picture. The wooden window, the verandah and the roof tiles are added by tools/landmarks/parts.py
import cv2,numpy as np,sys
S=sys.argv[1]; A=np.zeros((1024,1024,3),np.uint8); acg=lambda n: cv2.imread(f'{S}/acg/{n}/{n}_1K-JPG_Color.jpg'); R=lambda im,w,h: cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
p=R(acg('PaintedPlaster015'),512,512).astype(np.float32); p=p/p.mean((0,1))*225; A[:512,:512]=np.clip(p,0,255)
m=R(acg('CorrugatedSteel005'),256,256).astype(np.float32); A[512:768,768:]=np.clip(m/m.mean((0,1))*200,0,255)
cv2.imwrite(f'{S}/bl/parts.png',A); cv2.imwrite('public/tex/parts.webp',A,[cv2.IMWRITE_WEBP_QUALITY,84])
