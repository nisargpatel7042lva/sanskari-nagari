"""Builds the modelled landmarks. Run from the project folder (no Blender needed):
uv run --with numpy --with shapely --with mapbox-earcut --with trimesh --with embreex --with scipy --with scikit-image --with matplotlib --with fast-simplification --with fonttools --with brotli tools/landmarks/build.py museum tower ...
Then pack the files with:  node tools/landmarks/pack.mjs museum tower ..."""
import importlib, sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); RAW = os.environ.get('RAW', '.landmarks')
os.makedirs(RAW, exist_ok=True)
for n in sys.argv[1:]: t = time.time(); m = getattr(importlib.import_module(n), n)(); m.build(f'{RAW}/{n}.glb'); print(f'{time.time() - t:.0f} s')
