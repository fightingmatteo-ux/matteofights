import sys, json, numpy as np
sys.path.insert(0,'osmo-grade')
import osmo_grade as og
from PIL import Image, ImageDraw
src=sys.argv[1]
info=og.probe(src)
lut=og.Cube('DJI_P4P_DLog2_Rec709_65.cube')
times=[float(x) for x in sys.argv[3].split(',')]
frames=[og.grab(info,t,width=540) for t in times]
F=np.stack(frames)
wall=tuple(slice(*map(int,r.split(':'))) for r in sys.argv[4].split(','))
def lin(x): return np.clip(x,1e-4,1)**2.4
def patch(out,reg): return out[:,reg[0],reg[1]]
face=tuple(slice(*map(int,r.split(':'))) for r in sys.argv[5].split(','))
def run(gains,stops,c=1.0):
    ch=og.Chain('dlog2',None,lut,gains,stops)
    o=ch(F)
    return np.clip(og.s_curve(o,c,0.43),0,1) if c!=1 else o
gains=np.ones(3); stops=0.0
wall_w=float(sys.argv[2]) if len(sys.argv)>2 else 1.0  # 1 = fully neutral wall
for it in range(4):
    o=run(gains,stops)
    m=np.median(lin(patch(o,wall)).reshape(-1,3),0)
    step=(m[1]/m)**wall_w
    gains=og._norm_gains(gains*step)
# exposure: face luma 0.52 (median across the 3 frames' face patch)
lo,hi=-1,3
for _ in range(14):
    mid=(lo+hi)/2
    y=float(np.median(patch(run(gains,mid),face)@og.LUMA))
    lo,hi=(mid,hi) if y<0.50 else (lo,mid)
stops=(lo+hi)/2
o=run(gains,stops,1.06)
w=patch(o,wall).mean((0,1,2)); fc=patch(o,face)
Yw=float(w@og.LUMA)
st=og.image_stats(o)
print(json.dumps(dict(gains=gains.round(4).tolist(),stops=round(stops,3),wall_rgb=w.round(3).tolist(),wall_Y=round(Yw,3),face_Y=round(float((fc@og.LUMA).mean()),3),skin_angle=st.get('skin_angle'),clipped=st['clipped'],p99=st['p99']),indent=0))
json.dump(dict(gains=gains.tolist(),stops=stops,contrast=1.06),open(sys.argv[6],'w'))
# before/after stills
tiles=[]
for i,t in enumerate(times):
    b=frames[i]; a=o[i]
    tiles.append(np.concatenate([b,a],1))
Image.fromarray(og._u8(np.concatenate(tiles,0))).resize((540,int(540*0+ (960*3)/2))).save('grade_ba.jpg') if False else None
for i,t in enumerate(times):
    im=Image.fromarray(og._u8(np.concatenate([F[i]/F[i].max()*0+F[i], o[i]],1)))
    im.save(f'nb_{int(t)}.jpg',quality=92)
