from pathlib import Path
from base64 import b64encode
s=Path('workflows/viewer.html').read_text()
for k,p in [('THREE','node_modules/three/build/three.module.min.js'),('REFERENCE','Tan-transparent.png'),('MODEL','Tan-fitted.glb')]:
    s=s.replace('__'+k+'__',b64encode(Path(p).read_bytes()).decode())
Path('Tan-viewer.html').write_text(s+'\n<!--'+Path('node_modules/three/LICENSE').read_text()+'-->')
