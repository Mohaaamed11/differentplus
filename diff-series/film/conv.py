import zipfile,pickle,numpy as np,onnx,sys
from onnx import helper as h,numpy_helper as nh,TensorProto as T
def load(p):
    z=zipfile.ZipFile(p); root=z.namelist()[0].split('/')[0]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a:(st,off,size)
            if n=='OrderedDict': import collections; return collections.OrderedDict
            if n.endswith('Storage'): return n
            raise Exception((m,n))
        def persistent_load(s,pid):
            dt={'FloatStorage':np.float32,'HalfStorage':np.float16}[pid[1]]
            return np.frombuffer(z.read(f'{root}/data/{pid[2]}'),dt)
    d=U(z.open(f'{root}/data.pkl')).load(); d=d.get('params_ema',d.get('params',d))
    return {k:st[off:off+int(np.prod(sz))].reshape(sz).astype(np.float32) for k,(st,off,sz) in d.items()}
def build(w,out):
    ks=sorted({int(k.split('.')[1]) for k in w}); init=[];nodes=[];cur='x'
    for i in ks:
        W=w[f'body.{i}.weight']
        if W.ndim==4:
            init+=[nh.from_array(W,f'w{i}'),nh.from_array(w[f'body.{i}.bias'],f'b{i}')]
            nodes.append(h.make_node('Conv',[cur,f'w{i}',f'b{i}'],[f'o{i}'],kernel_shape=[3,3],pads=[1]*4))
        else:
            init.append(nh.from_array(W.reshape(-1,1,1),f'w{i}')); nodes.append(h.make_node('PRelu',[cur,f'w{i}'],[f'o{i}']))
        cur=f'o{i}'
    init.append(nh.from_array(np.array([1,1,4,4],np.float32),'sc'))
    nodes+=[h.make_node('DepthToSpace',[cur],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['x','','sc'],['up'],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric'),h.make_node('Add',['ps','up'],['y'])]
    g=h.make_graph(nodes,'g',[h.make_tensor_value_info('x',T.FLOAT,[None,3,None,None])],[h.make_tensor_value_info('y',T.FLOAT,None)],init)
    onnx.save(h.make_model(g,opset_imports=[h.make_opsetid('',17)],ir_version=9),out)
a=load('a.pth');build(a,'anime.onnx')
g=load('g.pth');n=load('gdn.pth');build({k:.5*g[k]+.5*n[k] for k in g},'gen.onnx')
