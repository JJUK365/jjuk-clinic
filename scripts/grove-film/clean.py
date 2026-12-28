"""사진(plate.png)의 고감도 잡티를 두 가지 세기로 걷어 낸다(DRUNet) → a14.npy, a8.npy. CPU 두 개로 14분쯤 걸린다"""
import torch,cv2,numpy as np,time
from drunet import load
torch.set_num_threads(2);P=cv2.imread('plate.png');H,W=P.shape[:2];net=load()
def dr(sig,T=512,pad=32):
    out=np.zeros((H,W,3),np.float32);ws=np.zeros((H,W,1),np.float32);S=T-2*pad;PP=cv2.copyMakeBorder(P,pad,T,pad,T,cv2.BORDER_REFLECT)
    r=np.minimum(1,(np.arange(T)+.5)/pad);r=np.minimum(r,r[::-1]).astype(np.float32);w=(r[:,None]*r[None])[...,None]
    for y in range(0,H,S):
        for x in range(0,W,S):
            c=PP[y:y+T,x:x+T];t=torch.from_numpy(c[:,:,::-1].copy()).permute(2,0,1)[None].float()/255;t=torch.cat([t,torch.full_like(t[:,:1],sig/255)],1)
            with torch.inference_mode():o=net(t)[0].permute(1,2,0).numpy()[:,:,::-1]*255
            y0,x0=y-pad,x-pad;a,b,cx,d=max(y0,0),min(y0+T,H),max(x0,0),min(x0+T,W);out[a:b,cx:d]+=(o*w)[a-y0:b-y0,cx-x0:d-x0];ws[a:b,cx:d]+=w[a-y0:b-y0,cx-x0:d-x0]
    return out/ws
t=time.time();a14=dr(14);print('14',round(time.time()-t),flush=True);np.save('a14.npy',a14.astype(np.float16));a8=dr(8);print('8',round(time.time()-t),flush=True);np.save('a8.npy',a8.astype(np.float16))
