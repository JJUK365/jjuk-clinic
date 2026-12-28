"""첫 화면의 짜임: 안개 낀 전나무 골짜기(실제 사진) 앞에 대나무 능선(실제 대나무 산비탈 사진)을 양옆으로 겹친다. 자리는 3840(휴대폰 1296) 화면 기준"""
from layer import *
SC=dict(
wide=dict(W=3840,H=2016,fir=(1.0,-310,-930),L=[
 ('far','mc',0.255,1307,970,0,[(-.1,.60),(.30,.555),(.42,.525),(.52,.525),(.62,.515),(.75,.48),(1.1,.48)]),
 ('mid','mr',.37,1760,420,1,[(-.1,1.02),(.44,.62),(.54,.545),(.64,.467),(.76,.378),(.88,.292),(1.,.21),(1.1,.15)]),
 ('mid','ml',.34,-20,900,1,[(-.1,.29),(.0,.315),(.07,.335),(.14,.360),(.24,.402),(.36,.475),(.48,.557),(.60,.64),(1.1,.98)]),
 ('near','nr',0.495,1586,587,0,[(-.1,1.1),(.40,.78),(.50,.69),(.60,.62),(.70,.55),(.82,.46),(.92,.38),(1.,.32),(1.1,.27)]),
 ('near','nl',0.507,-231,765,1,[(-.1,.35),(.0,.40),(.12,.475),(.25,.56),(.38,.64),(.50,.715),(.60,.82),(.70,.98),(1.1,1.4)])]),
tall=dict(W=1296,H=2356,fir=(.70,-835,-555),L=[
 ('far','mc',0.244,-89,680,1,[(-.1,.343),(.3,.336),(.5,.330),(.7,.320),(1.1,.278)]),
 ('mid','mr',.30,71,354,0,[(-.1,.59),(.3,.475),(.5,.42),(.7,.367),(.9,.315),(1.1,.265)]),
 ('mid','ml',.30,-480,1362,0,[(-.1,.285),(.05,.325),(.25,.378),(.45,.43),(.65,.485),(1.1,.61)]),
 ('near','nr',0.413,-268,836,0,[(-.1,.72),(.25,.60),(.5,.525),(.75,.455),(.95,.40),(1.1,.37)]),
 ('near','nl',0.448,-606,1061,1,[(-.1,.42),(.05,.455),(.25,.51),(.5,.58),(.75,.66),(1.1,.78)])]))
LUM=np.float32([.0722,.7152,.2126])
def grade(o,v=0.,gain=1.,gam=1.,sat=1.,tint=(1,1,1),mist=(0,0,0),k=0.,lift=1.):
    """희뿌연 기운(v)을 빼고, 밝기와 채도를 맞추고, 그늘에는 깊은 초록을 깐다. k 는 거리만큼 더하는 옅은 안개"""
    f=np.clip(o.astype(np.float32)/255-np.float32([.60,.60,.61])*v,0,None)/(1-v);y=(f@LUM)[...,None];f=np.clip(y+(f-y)*sat,0,1.5)**gam*gain*np.float32(tint)
    f=f+lift*np.exp(-y*9)*np.float32([.052,.075,.030]);f=f*255;f=np.where(f>205,205+(f-205)*.5,f);return f*(1-k)+np.float32(mist)*k
G=dict(far=dict(v=.20,gain=.80,gam=1.02,sat=1.10,tint=(1.10,1.02,.90),k=.20,mist=(176,186,168)),
 mid=dict(v=.21,gain=.90,gam=1.05,sat=1.12,tint=(1.07,1.0,.90),k=.06,mist=(170,184,166)),
 near=dict(v=.17,gain=.95,gam=1.10,sat=1.17,tint=(1.05,1.0,.90)))
SKY=np.float32([206,216,209])
FD=dict(far=(4,64),mid=(12,100),near=(26,96))                             # 가장자리에서 숲이 완전히 채워지기까지의 폭(사진 화소)
HZ=np.float32([132,160,136]);EH=dict(far=.12,mid=.34,near=.09)              # 능선 가장자리의 어두운 틈에 까는 옅은 안개
BRI=dict(tallml=1.34)                                                      # 사진의 그늘진 아래쪽을 쓰는 능선은 앞뒤와 밝기를 맞춘다
def green(o):
    """붉거나 갈색인 자리(마른 가지, 벌거벗은 그늘)를 숲 그늘 빛깔로"""
    L=cv2.cvtColor(np.clip(o/255,0,1).astype(np.float32),cv2.COLOR_BGR2LAB);a=L[...,1];w=ss(-7,1,a)*ss(0,6,L[...,0]);L[...,1]=a*(1-w)+(-7+(a+7)*.12)*w;L[...,2]=L[...,2]*(1-.45*w)+2.*w;return cv2.cvtColor(L,cv2.COLOR_LAB2BGR)*255
def piece(sc,l,W,H,Z,q):
    """한 겹을 화면 자리에 놓고 색까지 맞춘다: 색, 불투명도"""
    g,n,s,ox,oy,fl,P=l;c=SC[sc];x=ox*Z+(W-c['W']*Z)/2;y=oy*Z+(H-c['H']*Z)/2                 # W,H 에 여백이 있으면 가운데로
    P_=[((a*c['W']*Z+(W-c['W']*Z)/2)/W,(b*c['H']*Z+(H-c['H']*Z)/2)/H) for a,b in P]
    o,a,e=slope(P_,s*Z,x,oy,fl,W,H,q=q,fade=FD[g]) if g=='mid' else lay(P_,s*Z,x,y,fl,W,H,q=q,m=(W-c['W']*Z)/2,fade=FD[g]);o=grade(np.clip(o*BRI.get(sc+n,1.),0,255) if sc+n in BRI else o,**G[g]);o=green(o);e=EH[g]*e[...,None];return o*(1-e)+HZ*e,a
def back(sc,W,H,Z):
    """맨 뒤: 안개에 잠기며 물러나는 전나무 비탈(실제 사진). 밝기만 이 장면의 안개와 숲에 맞춘다"""
    c=SC[sc];im=cv2.imread('fir_g.png');s,ox,oy=c['fir'];k=s*Z;x=ox*Z+(W-c['W']*Z)/2;y=oy*Z+(H-c['H']*Z)/2
    if k<1:im=cv2.GaussianBlur(im,(0,0),max(.01,((1/k)**2-1)**.5*.4))
    b=cv2.warpAffine(im,np.float32([[k,0,x],[0,k,y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    u=(np.arange(W,dtype=np.float32)+.5-x)/k;v=(np.arange(H,dtype=np.float32)+.5-y)/k;e=((ss(0,520,u) if x>0 else 1)*(ss(4242,3820,u) if x+4242*k<W else 1)*np.ones(W,np.float32))[None,:,None]      # 화면 안에서 사진이 끝나는 쪽은 안개로 풀어 준다
    q=cv2.resize(im,(424,170),interpolation=cv2.INTER_AREA).astype(np.float32);q=cv2.GaussianBlur(q[:38],(0,0),9)[-1:].mean((0,1))[None,None];b=b*e+np.float32(q)*(1-e)
    Y=b@LUM;L=cv2.cvtColor(b/255,cv2.COLOR_BGR2LAB);t=np.interp(Y,[0,20,45,80,120,160,200,230,255],[0,30,54,86,119,150,180,199,212]).astype(np.float32)      # 옅은 안개는 하늘빛으로, 나무는 깊은 초록으로
    m=ss(70,205,Y);A=L[...,1]*.80-3.2*(1-m)-3.4*m;B=L[...,2]*.75+3.6*(1-m)+2.0*m
    g=cv2.cvtColor(np.dstack([np.zeros_like(t),A,B]),cv2.COLOR_LAB2BGR);G_=cv2.cvtColor(np.dstack([t,t,t])/255,cv2.COLOR_BGR2LAB)[...,0]
    return cv2.cvtColor(np.dstack([G_,A,B]),cv2.COLOR_LAB2BGR)*255
