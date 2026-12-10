"""Writes work/takes.json: cut points snapped to the quietest 10 ms in each gap (source = graded master, voice = original)."""
import json, wave, numpy as np
w = wave.open("assets/voice.wav"); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
hop = int(sr * 0.01); n = len(x) // hop
env = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
DUR = len(x) / sr

def lowest(a, b, near):
    ia, ib = max(0, int(a / .01)), min(n - 1, int(b / .01))
    seg = env[ia: ib + 1]; floor = seg.min()
    cand = [i for i in range(ia, ib + 1) if env[i] <= floor * 1.25 + 1e-4]
    return round(min(cand, key=lambda i: abs(i * .01 - near)) * .01, 2)

def s(t, lead):  return lowest(t - lead, t - .03, t - .55 * lead)      # range start before a word
def e(t, tail):  return min(DUR - .02, lowest(t + .03, t + tail, t + .6 * tail))  # range end after a word

T = {}
# hooks (lead-in word(s) are cut off the front and appended after the CTA: the loop)
bA = lowest(.44, .66, .56); bB = lowest(5.94, 6.12, 6.02); bC = lowest(11.68, 11.86, 11.76)
T["leadA"] = [0.0, bA]; T["hookA"] = [bA, e(4.02, .30)]
T["leadB"] = [s(5.68, .2), bB]; T["hookB"] = [bB, e(11.34, .16)]
T["leadC"] = [s(11.56, .12), bC]; T["hookC"] = [bC, e(15.74, .5)]
T["L12"] = [[s(16.76, .2), e(18.88, .14)], [s(19.46, .14), e(23.10, .32)]]
T["L3"] = [s(24.00, .16), e(27.76, .45)]
T["L45"] = [[s(28.48, .16), e(34.36, .12)], [s(34.74, .14), e(37.40, .08)], [s(38.06, .12), e(38.88, .1)], [s(39.28, .12), e(40.98, .45)]]
T["L6"] = [[s(41.58, .18), e(43.46, .14)], [s(43.86, .14), e(46.66, .4)]]
T["L7"] = [[s(47.28, .15), e(47.50, .05)], [s(48.02, .05), e(49.38, .12)], [s(49.78, .12), e(53.68, .12)], [s(54.44, .14), e(57.82, .55)]]
T["L8"] = [s(58.80, .16), e(63.30, .3)]
T["CTA"] = [s(64.12, .16), e(66.62, .2)]
cfg = {"src": "assets/raw.mp4", "audio_src": "assets/voice.wav", "words": "work/words.json", "speed": 1.0, "takes": T,
       "variants": {"A": ["hookA", "L12", "L3", "L45", "L6", "L7", "L8", "CTA", "leadA"],
                    "B": ["hookB", "L3", "L45", "L6", "L7", "L8", "CTA", "leadB"],
                    "C": ["hookC", "L12", "L3", "L45", "L6", "L7", "L8", "CTA", "leadC"]},
       "fix": {"ANYWAYS": "ANYWAYS"}}
json.dump(cfg, open("work/takes.json", "w"), indent=1)
for k, v in T.items(): print(k, v)
