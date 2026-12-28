"""휴대폰 화면의 가운데 능선(mid)에 쓸 자리를 찾는다: 사진의 어느 줄(y0), 어느 구간을 쓰면 능선에 햇빛 받은 우듬지가 고르게 이어지는지"""
from scene import *
from layer import _TOP
R4=np.arange(SEG.shape[0]);out=[]
for y0 in range(330,1700,24):
    on=choose(CY>y0,CY,np.full(len(CX),float(y0)),520.,_TOP);m=on[SEG];top=np.where(m.any(0),m.argmax(0),999).astype(float);X=np.arange(SEG.shape[1])
    g=SEG[np.clip(top,0,len(R4)-1).astype(int),X];ref=np.median(top)
    lit=np.clip(1-np.minimum(BR[g],1.15)/1.15,0,1)*2+np.clip(1-ABS[g],0,1)*1.6+DF[g]*2.5
    below=np.zeros(len(X))
    for k in range(6,96,10):r=np.clip(top+k,0,len(R4)-1).astype(int);below+=DF[SEG[r,X]]/9
    dev=np.abs(cv2.GaussianBlur(top.astype(np.float32)[None],(0,0),12)[0]-ref)/34;jump=np.abs(np.gradient(cv2.GaussianBlur(top.astype(np.float32)[None],(0,0),3)[0]));c=lit+1.6*below+.55*dev+.10*jump
    C=np.r_[0,np.cumsum(c)]
    for need,n in ((660,'ml'),(824,'mr')):
        w=(C[need:]-C[:-need])/need;b=np.percentile(np.lib.stride_tricks.sliding_window_view(c,need)[::20],96,axis=1)
        for x in range(0,len(w),20):out.append((n,w[x]+.35*b[x//20],y0,x,x+need))
for n in('ml','mr'):
    L=sorted([o for o in out if o[0]==n],key=lambda o:o[1]);k=[]
    for o in L:
        if all(abs(o[2]-q[2])>90 or abs(o[3]-q[3])>140 for q in k):k.append(o)
        if len(k)==6:break
    print(n,[(round(float(o[1]),2),o[2],o[3]*4,o[4]*4) for o in k])
