# Photo de la fiche : recadre l'affiche validée sur la trottinette et efface les textes du décor.
import sys,cv2,numpy as np
src,out=sys.argv[1:3]
I=cv2.imread(src);n=I.shape[0]
m=np.zeros(I.shape[:2],np.uint8)
s=I.max(2).astype(int)-I.min(2);bg=cv2.GaussianBlur(I,(0,0),n/50).max(2).astype(int)
# zone des textes, à gauche du guidon (trait oblique qui évite la potence et le câble)
box=[eval(a) for a in sys.argv[3:]]
for x0,y0,x1,y1 in box: m[int(y0*n):int(y1*n),int(x0*n):int(x1*n)]=255
I=cv2.inpaint(I,m,7,cv2.INPAINT_TELEA)
b=cv2.GaussianBlur(I,(0,0),n/120);mm=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),3)[...,None]/255.
I=(I*(1-mm)+b*mm).astype(np.uint8)
C=I[int(.215*n):int(.995*n),int(.22*n):n];cv2.imwrite(out,cv2.resize(C,(1100,1100),interpolation=cv2.INTER_AREA),[1,88])
