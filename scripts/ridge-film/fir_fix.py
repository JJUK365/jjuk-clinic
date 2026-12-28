"""fir_c.png -> fir_g.png. 전나무 사진에서 하얗게 눈에 띄는 마른 나무와 줄기를 지운다(LaMa). 붓 로고 바로 옆에 서게 되어 흠집처럼 보이기 때문이다"""
import cv2,numpy as np,torch,time
from lama import load
O=cv2.imread('fir_c.png');net=load()
def erase(boxes,x0,y0,w,h):
    m=np.zeros((h,w),np.uint8)
    for a,b,c,d in boxes:m[b-y0:d-y0,a-x0:c-x0]=1
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32);c=O[y0:y0+h,x0:x0+w];t=torch.from_numpy(c[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;s=time.time()
    with torch.inference_mode():o=net(t,torch.from_numpy(m)[None,None])[0].permute(1,2,0).numpy()[:,:,::-1]*255
    a=np.maximum(cv2.GaussianBlur(m,(0,0),1.6),m)[...,None];O[y0:y0+h,x0:x0+w]=(o*a+c*(1-a)+.5).clip(0,255).astype(np.uint8);print('지움',(x0,y0),round(time.time()-s),'s',flush=True)
erase([(1733,1476,1749,1552),(1755,1440,1773,1556),(1805,1404,1821,1450),(1822,1426,1840,1486),(1788,1506,1822,1534),(1850,1544,1872,1610),(1836,1606,1884,1690),(1820,1670,1886,1700),(1826,1696,1884,1792)],1600,1376,512,512)
erase([(1932,1740,1996,1862)],1744,1552,448,448)
erase([(2734,1540,2772,1620),(2764,1580,2802,1910),(2796,1736,2860,1770)],2560,1504,512,512)
# ---------- 튄 색 점을 지우고, 나무가 드러난 어두운 곳은 사진의 원래 결을 더 살린다(안개는 매끈하게 둔다)
from layer import ss
L=cv2.cvtColor(O.astype(np.float32)/255,cv2.COLOR_BGR2LAB);B=[cv2.blur(L[...,i],(41,41)) for i in (1,2)];d=np.abs(L[...,1]-B[0])+np.abs(L[...,2]-B[1]);k=((d>24)&(L[...,2]<-6)).astype(np.uint8)|((d>30)&(L[...,1]>8)).astype(np.uint8)
n,c,st,_=cv2.connectedComponentsWithStats(k);z=np.isin(c,[i for i in range(1,n) if st[i,4]<400]).astype(np.uint8);O=cv2.inpaint(O,cv2.dilate(z,np.ones((9,9),np.uint8)),5,cv2.INPAINT_TELEA)
c=O.astype(np.float32);r=cv2.imread('fir_raw.png').astype(np.float32);d=cv2.imread('fir_c.png').astype(np.float32);Y=cv2.GaussianBlur(cv2.cvtColor(O,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),9)
same=(np.abs(c-d).max(-1)<1.5).astype(np.float32);same=cv2.GaussianBlur(cv2.erode(same,np.ones((9,9),np.uint8)),(0,0),2);g=np.clip((r-d).mean(-1),-16,16);o=c+(g*.34*(1-ss(95,150,Y))*same)[...,None];s=o-cv2.GaussianBlur(o,(0,0),1.6);o=o+np.clip(s,-14,14)*(.55*(1-ss(110,165,Y)))[...,None]
cv2.imwrite('fir_g.png',np.clip(o+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
