# M2 Competition: A11 WHX

A walk-around 3D BMW M2 Competition (F87) on a race grid at golden hour. The body was modelled in Blender from 16 photos of the real car.

## Run it

The page loads its models with `fetch`, so it needs a web server:

```
cd site
python3 -m http.server 8000
```

Then open http://localhost:8000. three.js r187 loads from jsDelivr, so you need to be online.

Controls: W A S D or thumb stick to walk, drag to look, C to crouch, click a door to open it. The toolbar has orbit, preset views, doors, lights and stills.

## What's here

| Folder | Contents |
|---|---|
| `site/` | The finished page: `index.html`, `app.js`, models, textures, stills |
| `blender/` | `car_final.blend` (868k triangles, for renders), `car_web.blend` (438k, for the browser), `track.blend` |
| `stills/` | Full-size Cycles renders |
| `scripts/` | The Python and Node build scripts |

## How it was built

1. `ba.py` works out the camera positions and about 60 landmarks from the photos, scaled from the number plate and wheelbase.
2. `cage.py` and `surf.py` hold the body surface; `trace.py` projects panel lines traced on the photos onto it.
3. `build_body.py`, `build_detail.py` and `build_interior.py` build the car. `build_track.py` builds the grid.
4. `mats.py` holds materials; `final.py` renders the stills.
5. `ao.py`, `pack.mjs` and the page itself make the browser version.

The scripts use absolute paths under `/home/claude/m2`, so change those before running them. Blender runs through the `bpy` Python package (5.3.1). The original driveway photos are not included; `ba.py` holds the measurements taken from them, but `textures.py` and the comparison scripts need the photos to run again.

## Credits

- Sky: "Spruit Sunrise" from Poly Haven (CC0), taken from the three.js examples
- three.js (MIT), meshoptimizer (MIT)
- Badge and tail light textures are cropped from photos of the car. BMW, the roundel and M are trademarks of BMW AG. This is a personal project, not connected with BMW. Trackside brands are invented.
