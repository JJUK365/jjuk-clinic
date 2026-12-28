"""여는 장면(assets/calm.css의 .hero-dawn)에 쓰는 안개 두 가지를 만든다.
쓰는 법: python3 veil.py wide <저장 폴더>  /  python3 veil.py tall <저장 폴더>
1) 고르게 깔린 안개: 첫 장면을 크게 흐려 안개 빛깔과 섞은 아주 작은 그림(wide.txt, tall.txt). calm.css의 --mist-wide, --mist-tall 에 글자로 적어 넣는다
2) 흘러가는 안개 무리(mist.webp, PC 장면에서만 만든다): 투명한 구름결"""
import sys,io,base64
from film import *
from PIL import Image
R=sys.argv[2].rstrip('/')+'/';F0=cv2.resize((frame(0.)/257.).astype(np.float32),(W0//16,H0//16),interpolation=cv2.INTER_AREA);F0=cv2.GaussianBlur(F0,(0,0),W0/16/(9 if TALL else 16),borderType=cv2.BORDER_REPLICATE)
MR=np.moveaxis(MC,0,-1)[...,::-1]
def tone(w,h):
    x=((np.arange(w)+.5)/w*W/ST).astype(np.float32);y=((np.arange(h)+.5)/h*H/ST).astype(np.float32);m=cv2.remap(MR.astype(np.float32),*np.meshgrid(x,y),cv2.INTER_LINEAR);return .66*m+.34*cv2.resize(F0,(w,h),interpolation=cv2.INTER_LINEAR)
w,h=(36,66) if TALL else (80,42)
b=io.BytesIO();Image.fromarray(tone(w,h).clip(0,255).round().astype(np.uint8)).save(b,'WEBP',lossless=True,quality=100,method=6);u='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode();open(R+f'{sc}.txt','w').write(u);print(sc,w,h,len(b.getvalue()),'B')
if sc=='wide':
    w,h=720,360;r=np.random.default_rng(int(os.environ.get('SEED',12)))
    def nz(sx,sy):n=cv2.GaussianBlur(r.standard_normal((h+240,w+240)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy);return (n-n.mean())/n.std()
    o=sum(a*nz(74/k,31/k) for k,a in ((1,1.),(2,.42),(4,.17),(8,.06)))
    gy_,gx_=np.mgrid[0:o.shape[0],0:o.shape[1]].astype(np.float32);o=cv2.remap(o,gx_+nz(60,34)*17,gy_+nz(60,34)*9,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)[120:-120,120:-120];o=(o-o.mean())/o.std()
    a=np.clip((o+1.2)/3.4,0,1);a=a*a*(3-2*a);v=(np.arange(h)+.5)/h                                  # 짙고 옅음이 부드럽게 이어지는 안개 무리
    a=a*np.interp(v,[0,.18,.5,1.],[.70,.86,.92,.80])[:,None];c=np.float32([214,222,215])[None,None]*(1-.10*ss(.25,.75,v))[:,None,None];c=np.repeat(c,w,1)
    im=np.dstack([c,a*255]).clip(0,255).round().astype(np.uint8);Image.fromarray(im,'RGBA').save(R+'mist.webp',quality=80,alpha_quality=100,method=6);print('mist.webp',os.path.getsize(R+'mist.webp')//1024,'KB')
