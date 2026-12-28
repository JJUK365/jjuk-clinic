import pickle,zipfile,io,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
torch.set_num_threads(2)
# ---- 가중치만 읽는다: 허용한 것 외의 클래스는 빈 껍데기로 둔다(코드 실행 없음)
class Obj:
    def __init__(s,*a):pass
    def __setstate__(s,d):s.__dict__.update(d if isinstance(d,dict) else {'_state':d})
def weights(path):
    z=zipfile.ZipFile(path);root=z.namelist()[0].split('/')[0]
    types={'FloatStorage':np.float32,'LongStorage':np.int64,'DoubleStorage':np.float64,'IntStorage':np.int32,'BoolStorage':np.bool_,'HalfStorage':np.float16}
    def rebuild(storage,off,size,stride,*a):
        arr=storage[off:]
        if len(size)==0:return torch.tensor(arr[0].item())
        return torch.from_numpy(np.lib.stride_tricks.as_strided(arr,size,[s*arr.itemsize for s in stride]).copy())
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if m=='torch._utils' and n in('_rebuild_tensor_v2','_rebuild_tensor'):return rebuild
            if m=='torch' and n in types:return type(n,(),{'dt':types[n]})
            if m=='collections' and n=='OrderedDict':
                import collections;return collections.OrderedDict
            if m=='torch.jit._pickle':return lambda *a:a[0] if a else None
            if m.startswith('__torch__') or m=='__torch__':return type(n,(Obj,),{})
            raise pickle.UnpicklingError(f'{m}.{n}')
        def persistent_load(s,p):
            _,t,key,dev,num=p;return np.frombuffer(z.read(f'{root}/data/{key}'),dtype=t.dt)
    o=U(io.BytesIO(z.read(f'{root}/data.pkl'))).load();sd={}
    def walk(x,pre):
        for k,v in vars(x).items():
            if isinstance(v,torch.Tensor):sd[pre+k]=v
            elif isinstance(v,Obj):walk(v,pre+k+'.')
    walk(o,'');return sd
class FU(nn.Module):
    def __init__(s,c):
        super().__init__();s.conv_layer=nn.Conv2d(c*2,c*2,1,bias=False);s.bn=nn.BatchNorm2d(c*2)
    def forward(s,x):
        b,c,h,w=x.shape;f=torch.fft.rfftn(x,dim=(-2,-1),norm='ortho')
        f=torch.stack((f.real,f.imag),2).reshape(b,c*2,h,w//2+1);f=F.relu(s.bn(s.conv_layer(f)))
        f=f.reshape(b,c,2,h,w//2+1);return torch.fft.irfftn(torch.complex(f[:,:,0],f[:,:,1]),s=(h,w),dim=(-2,-1),norm='ortho')
class ST(nn.Module):
    def __init__(s,i,o):
        super().__init__();s.conv1=nn.Sequential(nn.Conv2d(i,o//2,1,bias=False),nn.BatchNorm2d(o//2),nn.ReLU());s.fu=FU(o//2);s.conv2=nn.Conv2d(o//2,o,1,bias=False)
    def forward(s,x):x=s.conv1(x);return s.conv2(x+s.fu(x))
class FFC(nn.Module):
    def __init__(s,i,o,k,gi,go,stride=1,pad=0):
        super().__init__();ig=int(i*gi);il=i-ig;og=int(o*go);ol=o-og
        mk=lambda a,b:nn.Conv2d(a,b,k,stride,pad,bias=False,padding_mode='reflect')
        s.convl2l=mk(il,ol) if il and ol else None;s.convl2g=mk(il,og) if il and og else None
        s.convg2l=mk(ig,ol) if ig and ol else None;s.convg2g=ST(ig,og) if ig and og else None
    def forward(s,x):
        l,g=x if isinstance(x,tuple) else (x,None);ol=og=0
        if s.convl2l is not None:ol=s.convl2l(l)
        if s.convg2l is not None:ol=ol+s.convg2l(g)
        if s.convl2g is not None:og=s.convl2g(l)
        if s.convg2g is not None:og=og+s.convg2g(g)
        return ol,og
class Block(nn.Module):
    def __init__(s,i,o,k,gi,go,stride=1,pad=0):
        super().__init__();s.ffc=FFC(i,o,k,gi,go,stride,pad);og=int(o*go);s.bn_l=nn.BatchNorm2d(o-og);s.bn_g=nn.BatchNorm2d(og) if og else None
    def forward(s,x):
        l,g=s.ffc(x);l=F.relu(s.bn_l(l));return (l,F.relu(s.bn_g(g))) if s.bn_g is not None else l
class Res(nn.Module):
    def __init__(s,d):super().__init__();s.conv1=Block(d,d,3,.75,.75,1,1);s.conv2=Block(d,d,3,.75,.75,1,1)
    def forward(s,x):
        l,g=s.conv2(s.conv1(x));return x[0]+l,x[1]+g
class Cat(nn.Module):
    def forward(s,x):return torch.cat(x,1)
class Gen(nn.Module):
    def __init__(s):
        super().__init__();m=[nn.ReflectionPad2d(3),Block(4,64,7,0,0),Block(64,128,3,0,0,2,1),Block(128,256,3,0,0,2,1),Block(256,512,3,0,.75,2,1)]
        m+=[Res(512) for _ in range(18)]+[Cat()]
        for a,b in((512,256),(256,128),(128,64)):m+=[nn.ConvTranspose2d(a,b,3,2,1,1),nn.BatchNorm2d(b),nn.ReLU()]
        m+=[nn.ReflectionPad2d(3),nn.Conv2d(64,3,7),nn.Sigmoid()];s.model=nn.Sequential(*m)
    def forward(s,img,mask):
        p=s.model(torch.cat([img*(1-mask),mask],1));return mask*p+(1-mask)*img
def load():
    sd=weights('big-lama.pt');g=Gen()
    pre=[k[:-len('model.1.ffc.convl2l.weight')] for k in sd if k.endswith('model.1.ffc.convl2l.weight')][0]
    own=g.state_dict();new={}
    for k in own:
        if k.endswith('num_batches_tracked'):new[k]=own[k];continue
        t=sd[pre+k];assert t.shape==own[k].shape,(k,t.shape,own[k].shape);new[k]=t
    g.load_state_dict(new);print('LaMa 가중치',len(new),flush=True);return g.eval()
if __name__=='__main__':load()
