"""Transforma foto em plano de câmera (parallax por profundidade) e vídeo em plano vertical 1080x1920."""
import numpy as np,cv2,onnxruntime as ort,subprocess
B='/tmp/claude-0/s/383307807710/scratchpad/'; W,H,FPS=1080,1920,30; _s=None
def crop916(im,fx=.5,fy=.5):
    h,w=im.shape[:2]
    if w/h>W/H: nw=int(h*W/H); x=int((w-nw)*fx); im=im[:,x:x+nw]
    else: nh=int(w*H/W); y=int((h-nh)*fy); im=im[y:y+nh]
    return im
def depth(im):
    global _s
    if _s is None:
        o=ort.SessionOptions(); o.intra_op_num_threads=2; _s=ort.InferenceSession(B+'models/depth_anything_v2_vits_dynamic.onnx',o,providers=['CPUExecutionProvider'])
    x=cv2.resize(im,(434,770),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255; x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    d=_s.run(None,{_s.get_inputs()[0].name:x})[0].squeeze(); d=(d-d.min())/(np.ptp(d)+1e-6)
    d=cv2.dilate(d.astype(np.float32),np.ones((5,5))); return cv2.GaussianBlur(cv2.resize(d,(W//4,H//4)),(0,0),4)
def photo_frames(path,dur,move='in',fx=.5,fy=.5,amt=1.0,zoom=1.0):
    im=cv2.imread(path); im=crop916(im,fx,fy)
    if zoom>1: h,w=im.shape[:2]; a,b=int(w/zoom),int(h/zoom); x,y=int((w-a)*fx),int((h-b)*fy); im=im[y:y+b,x:x+a]
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA if im.shape[1]>W else cv2.INTER_LANCZOS4)
    d=cv2.resize(depth(im),(W,H)); gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); cx,cy=W/2,H/2
    n=int(round(dur*FPS)); p=(d-.35)
    for i in range(n):
        u=i/max(n-1,1); s=u-.5; z=1.07; ox=oy=0; dz=0
        if move=='in': z=1.05+.05*u; dz=.07*s
        elif move=='out': z=1.10-.05*u; dz=-.07*s
        elif move=='right': ox=46*s
        elif move=='left': ox=-46*s
        elif move=='up': oy=-44*s; z=1.08
        elif move=='down': oy=44*s; z=1.08
        if move in('left','right'): z=1.07+.015*u
        k=1/z-(dz*p*amt); mx=cx+(gx-cx)*k+ox*(.35+1.1*p*amt); my=cy+(gy-cy)*k+oy*(.35+1.1*p*amt)
        yield cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
