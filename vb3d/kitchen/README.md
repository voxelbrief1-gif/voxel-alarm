# Kitchen Shorts kit (Playnox Short 2 series)
12 s loop, no voice, one HUD pill, own 3D models only. First used Dec 27 2026 (GTA 6 donut shop).

## Next game in 5 steps
1. Pick the game and ONE rule its players know (wanted level, spray shop). The gag = that rule goes wrong in a kitchen.
2. Hero: a new class like `Car` in `src/cars.py` (root, body, moving parts, `place()` per frame). Own or CC0/CC BY model, never game art. Kitchen, lights, neon, flying bits, splashes and the camera come from `stage.py` unchanged.
3. Shots: copy one `sc_*.py`, keep `build(k)` (k = camera). `rk.py` SEG = module, global start, local start, length, camera. More cameras on one scene = more cuts for free.
4. Low-size check: `python rk.py o/an 0.25 6 0-359:3`, look at a frame sheet. About 6 minutes on 4 cores.
5. Counter `hudg.py`, sound `audiog.py` (all built in `synth.py`, 120 bpm, 15 frames a beat), then on GitHub vb_3d.yml: `prep.sh` first, `kitchen/render.sh "1.0 24 0-359"` with 18 shards, `kitchen/finish.sh "<name> 2 14 360"`.

## Rules learned
- Frame 0 = subject whole, close, bright, moving. A cut about every 1.1 s. The loop hides behind something that covers the lens.
- Keep subjects in the lower half: aim the camera about 5 cm above them, so the table does not fill the bottom.
- Width at distance d with a 40 mm lens = d x 0.5. A toy car is 11 cm.
- Never key a jump between two shots in one segment (motion blur smears it): make a second segment.
- Credit the car: "Car Concept" by Eric Chadwick / DGG, CC BY 4.0.

## Order of runs (vb_3d.yml, ref=px-kitchen-next), learned Dec 26 2026
1. Low-size animatic locally: rk.py o/as .3 8 0-359:3, look at every shot. 2. ONE full-size frame per shot locally (about 95 s each on 4 cores) and look at the frame edges BEFORE the farm run: signs, side props and side cars touched the edge here and cost a second render.
3. kitchen/render.sh "1.0 24 0-359", 18 shards, about 25-30 min per shard; the queue is shared (20 at once). A fix = same job name with a prefix: "1.0 24 105-148 x" (letters win over the first run).
4. kitchen/finish.sh "<name> 0 14 360" -> video + sound. 5. kitchen/final.sh "<name> <folder in BUILDS>" -> cover, Instagram/Facebook copy, all three on Drive.
Next game: new sc_*.py + SEG in rk.py + hudg.py + audiog.py + cov.py; kitchen, lights, cars, camera moves, sound toolbox and the scripts above stay.
