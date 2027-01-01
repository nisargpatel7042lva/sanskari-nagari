# python 1-pictures.py   Takes the pictures out of the downloaded models in src/
import json,struct,io,sys; from PIL import Image, ImageDraw
T=[]; 
for i in '2 20 29 42 66 188 47 230 b19 b0 b47'.split():
    b=open(f'src/{i}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bin=b[28+n:]; lic=j['asset'].get('extras',{}); print(i,lic.get('title'),'|',lic.get('author'),'|',lic.get('license'),'|',lic.get('source'))
    for m in j['materials']:
        p=m.get('pbrMetallicRoughness',{}); t=p.get('baseColorTexture') or m.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness',{}).get('diffuseTexture')
        if not t: continue
        im=j['images'][j['textures'][t['index']]['source']]; v=j['bufferViews'][im['bufferView']]; o=v.get('byteOffset',0); I=Image.open(io.BytesIO(bin[o:o+v['byteLength']])); I.save(f"src/{i}__{m['name'].replace(' ','_')}.png"); T.append((f"{i} {m['name'][:18]} {I.size} {I.mode}",I.convert('RGB')))
