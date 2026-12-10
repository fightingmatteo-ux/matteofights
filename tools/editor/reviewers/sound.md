LENS: SOUND. You cannot hear it, so you judge from measurements: read every `<V>_sound.md` and look at every `<V>_sound.png`
(spectrogram: green strip = he is talking, red lines = sound cues, yellow boxes = seconds flagged for masking), plus the sound
cue list at the bottom of each `<V>.md`. The library is described in `content-bank/sfx/index.json`; the music in
`production/listicles/music/tracks.json`; how the mix is built in `production/editing/reel-kit/editorial/sound_design.py`.

The owner's standing notes: he rejected generated ticks and key tones ("a weird beep thing all the time"), wants real SFX and
music, and rejects cheap library beds nobody has listened to. Voice comes first: never denoise or time-stretch it.

Check and report with times: (1) loudness: final mix near -14 LUFS, true peak under -1 dBTP; (2) every "MASKING RISK" second and
every cue flagged "COULD COVER A WORD": is a word really at risk there, and what to lower by how much; (3) the machine-listening
result: any caption word the machine no longer hears in the mix is a likely masked or clipped word (ignore words that are only
in the lead-in at the very end); (4) repetition: any sample used so often or so regularly that it becomes a new tic; (5) dead
stretches: more than ~8 s with no sound event while the picture changes; (6) hard picture changes with no sound, and sounds with
no picture change; (7) the cutaway sound (real pad hits, ring ambience): level and whether it could jar; (8) music: is it
audible at all under the voice, does it lift where the picture needs it, does the start point make sense, does the track's
character fit this reel's tone (say this is a guess from its description); (9) the first 1 s and the last 1 s: nothing may sit
on the first word, and the loop from the last frame to frame 0 must not thump.
Give exact level changes in dB per cue. Say plainly what only ears can judge.
