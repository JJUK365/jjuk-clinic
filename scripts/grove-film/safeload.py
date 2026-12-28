"""옛 형식의 가중치 파일에서 숫자(텐서)만 읽는다. 파일 안의 코드는 실행하지 않는다."""
import pickle,struct,collections,torch,numpy as np
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n)==('collections','OrderedDict'):return collections.OrderedDict
        if m=='torch._utils' and n in('_rebuild_tensor_v2','_rebuild_parameter'):return (lambda st,off,size,stride,*a:('T',st,off,size,stride)) if n=='_rebuild_tensor_v2' else (lambda d,*a:d)
        if m=='torch' and n in('FloatStorage','LongStorage','HalfStorage'):return n
        raise pickle.UnpicklingError(f'막은 항목: {m}.{n}')
    def persistent_load(s,p):
        assert p[0]=='storage';return ('S',p[1],p[2],p[4])
def load(path):
    with open(path,'rb') as f:
        assert U(f).load()==0x1950a86a20f9469cfc6c;U(f).load();U(f).load();obj=U(f).load();keys=U(f).load();st={}
        def walk(o):
            if isinstance(o,tuple) and o and o[0]=='T':st[o[1][2]]=o[1]
            elif isinstance(o,dict):[walk(v) for v in o.values()]
        walk(obj);data={}
        for k in keys:
            n,=struct.unpack('<q',f.read(8));dt={'FloatStorage':np.float32,'LongStorage':np.int64,'HalfStorage':np.float16}[st[k][1]];data[k]=np.frombuffer(f.read(n*np.dtype(dt).itemsize),dt).copy()
    def conv(o):
        if isinstance(o,tuple) and o and o[0]=='T':return torch.as_strided(torch.from_numpy(data[o[1][2]]),tuple(o[3]),tuple(o[4]),o[2]).clone()
        if isinstance(o,dict):return {k:conv(v) for k,v in o.items()}
        return o
    return conv(obj)
