import openvino as ov,cv2,numpy as np,os
from concurrent.futures import ThreadPoolExecutor
c=ov.Core(); m=c.read_model('anime.onnx'); m.reshape([1,3,854,480]); k=c.compile_model(m,'CPU',{'PERFORMANCE_HINT':'THROUGHPUT'}); q=ov.AsyncInferQueue(k,4)
ex=ThreadPoolExecutor(3)
def save(y,p):
    y=(y.clip(0,1)*255).astype(np.uint8).transpose(1,2,0)[:,:,::-1]
    cv2.imwrite(p,cv2.resize(y,(1080,1922),interpolation=cv2.INTER_AREA)[1:1921],[1,97])
futs=[]
q.set_callback(lambda r,p:futs.append(ex.submit(save,r.get_output_tensor(0).data[0].copy(),p)))
for c_ in(5,4,2,3):
    os.makedirs(f'v{c_}',exist_ok=True);v=cv2.VideoCapture(f'../hf/c{c_}.mp4');i=0
    while True:
        ok,f=v.read()
        if not ok:break
        q.start_async({0:f[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255},f'v{c_}/{i:04d}.jpg');i+=1
        while sum(not x.done() for x in futs[-12:])>8: futs[-9].result()
    print(c_,i,flush=True)
q.wait_all();ex.shutdown();print('done',flush=True)
