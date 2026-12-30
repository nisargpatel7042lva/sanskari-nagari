# Photo materials for ordinary buildings, all in one picture
import cv2,numpy as np,sys
S=sys.argv[1]; A=np.zeros((1024,1024,3),np.uint8); acg=lambda n: cv2.imread(f'{S}/acg/{n}/{n}_1K-JPG_Color.jpg'); R=lambda im,w,h: cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
p=R(acg('PaintedPlaster015'),512,512).astype(np.float32); p=p/p.mean((0,1))*225; A[:512,:512]=np.clip(p,0,255)
z=cv2.imread(f'{S}/refs/img/110424530.jpg'); h,w=z.shape[:2]; A[:512,512:]=R(z[int(h*.075):int(h*.93),int(w*.03):int(w*.97)],512,512)
z=cv2.imread(f'{S}/refs/img/73257831.jpg'); k=z.shape[1]/480; q=np.float32([[288*k,186*k],[362*k,188*k],[362*k,237*k],[288*k,238*k]]); A[512:,:512]=cv2.convertScaleAbs(cv2.warpPerspective(z,cv2.getPerspectiveTransform(q,np.float32([[0,0],[512,0],[512,512],[0,512]])),(512,512),flags=cv2.INTER_CUBIC),alpha=1.02)
m=R(acg('CorrugatedSteel005'),256,256).astype(np.float32); A[512:768,768:]=np.clip(m/m.mean((0,1))*200,0,255)
z=cv2.imread(f'{S}/refs/big/65468771.jpg'); q=np.float32([[1600,1170],[1695,1150],[1640,1245],[1500,1275]]); A[768:,768:]=cv2.warpPerspective(z,cv2.getPerspectiveTransform(q,np.float32([[0,0],[256,0],[256,256],[0,256]])),(256,256),flags=cv2.INTER_CUBIC)
cv2.imwrite(f'{S}/bl/parts.png',A); cv2.imwrite('public/tex/parts.webp',A,[cv2.IMWRITE_WEBP_QUALITY,84])
