import json, sys, numpy as np, librosa
y, sr = librosa.load("voice.wav", sr=16000)
W = json.load(open("words.json"))
C = {
 "hookA": [(43.3,48.6),(50.4,54.5),(55.5,60.4)],
 "hookB": [(35.1,40.0)],
 "claim": [(63.5,66.7),(67.7,69.7)],
 "age12": [(82.7,87.4),(88.5,91.6)],
 "friend": [(95.4,99.7),(101.1,104.6)],
 "fightme": [(106.6,108.8),(109.9,112.1)],
 "tackle": [(123.0,129.2),(131.4,137.2)],
 "stupid": [(139.6,143.4),(150.5,155.3),(156.2,159.7),(163.0,166.9)],
 "lesson": [(167.2,170.9),(177.7,183.5)],
 "striking": [(187.4,190.8),(192.4,194.7),(196.4,199.5)],
 "distance": [(203.6,207.5),(208.6,213.3),(216.9,221.1)],
 "same": [(225.8,229.8),(231.5,235.9),(237.6,241.9)],
 "love": [(244.5,247.9),(247.9,251.3),(252.6,255.6),(256.7,259.2),(260.3,263.3)],
 "cta": [(268.3,272.5)],
}
print(f"{'take':9}{'range':>15}{'dur':>5}{'wps':>5}{'gap':>5}{'dB':>6}{'f0sd':>6}{'dyn':>5}  text")
for k, rs in C.items():
    for a, b in rs:
        ws = [w for w in W if a - 0.05 <= w["start"] and w["end"] <= b + 0.15]
        gaps = [ws[i+1]["start"] - ws[i]["end"] for i in range(len(ws) - 1)]
        seg = y[int(a*sr):int((b+0.1)*sr)]
        rms = librosa.feature.rms(y=seg, frame_length=1024, hop_length=256)[0]
        db = 20*np.log10(np.sqrt((seg**2).mean())+1e-9)
        f0 = librosa.yin(seg, fmin=70, fmax=300, sr=sr, frame_length=1024)
        v = rms > 0.5*np.median(rms); f0v = f0[:len(v)][v[:len(f0)]]
        st = 12*np.log2(f0v/np.median(f0v)) if len(f0v) else np.array([0])
        dyn = 20*np.log10((np.percentile(rms, 95)+1e-6)/(np.percentile(rms[rms>np.percentile(rms,30)], 10)+1e-6))
        txt = ' '.join(w["text"].strip() for w in ws)
        print(f"{k:9}{a:7.1f}-{b:6.1f}{b-a:5.1f}{len(ws)/(b-a):5.1f}{max(gaps) if gaps else 0:5.2f}{db:6.1f}{st.std():6.2f}{dyn:5.1f}  {txt[:70]}")
