import sys, json, numpy as np
sys.path.insert(0,'osmo-grade')
import osmo_grade as og
src, out = sys.argv[1], sys.argv[2]
p=json.load(open('grade_params.json'))
lut=og.Cube('DJI_P4P_DLog2_Rec709_65.cube')
ch=og.Chain('dlog2',None,lut,p['gains'],p['stops'])
fn=lambda x: np.clip(og.s_curve(ch(x),p['contrast'],0.43),0,1)
og.write_cube('start_here_grade.cube', fn, 65, 'DJI D-Log2 to Rec709 + exposure/WB/contrast only')
info=og.probe(src)
vf=f"scale={og._inopt(info)},format=gbrp16le,lut3d=file='start_here_grade.cube':interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p"
import subprocess
cmd=["ffmpeg","-y","-v","error","-i",src,"-map","0:v:0","-vf",vf,"-sws_dither","ed","-c:v","libx264","-preset","slow","-crf","14","-g","15","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-an",out]
r=subprocess.run(cmd,capture_output=True); print(r.returncode, r.stderr.decode()[-500:])
