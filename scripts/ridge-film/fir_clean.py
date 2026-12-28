"""전나무 산골 사진의 고감도 잡티를 걷어 낸다(DRUNet). fir_raw.png -> fir_c.png. CPU 두 개로 7분쯤 걸린다"""
import torch,cv2,numpy as np,time
from drunet import load
torch.set_num_threads(2);P=cv2.imread('fir_raw.png');H,W=P.shape[:2];net=load();sig,T,pad=11,512,32
out=np.zeros((H,W,3),np.float32);ws=np.zeros((H,W,1),np.float32);S=T-2*pad;PP=cv2.copyMakeBorder(P,pad,T,pad,T,cv2.BORDER_REFLECT);r=np.minimum(1,(np.arange(T)+.5)/pad);r=np.minimum(r,r[::-1]).astype(np.float32);w=(r[:,None]*r[None])[...,None];t0=time.time()
for y in range(0,H,S):
    for x in range(0,W,S):
        c=PP[y:y+T,x:x+T];t=torch.from_numpy(c[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;t=torch.cat([t,torch.full_like(t[:,:1],sig/255)],1)
        with torch.inference_mode():o=net(t)[0].permute(1,2,0).numpy()[:,:,::-1]*255
        y0,x0=y-pad,x-pad;a,b,c0,d=max(y0,0),min(y0+T,H),max(x0,0),min(x0+T,W);out[a:b,c0:d]+=(o*w)[a-y0:b-y0,c0-x0:d-x0];ws[a:b,c0:d]+=w[a-y0:b-y0,c0-x0:d-x0]
o=out/ws;o=.86*o+.14*P;cv2.imwrite('fir_c.png',o.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]);print('done',round(time.time()-t0),'s')
