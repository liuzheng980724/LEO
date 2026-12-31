import base64, json, time, sys
from pathlib import Path
from urllib.request import urlopen, Request

base = 'http://127.0.0.1:8199/'
graph = json.load(open('custom_nodes/leo/workflow.api.json'))
if '--search' in sys.argv:
    graph['1']['inputs']['question']='光合作用'
    graph['2']['inputs']['online']=True
elif len(sys.argv)>1:
    graph['1']['inputs']['wav'] = base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
start = time.monotonic()
r = json.load(urlopen(Request(base+'prompt', json.dumps({'prompt':graph}).encode(), {'Content-Type':'application/json'})))
pid = r['prompt_id']
for _ in range(600):
    time.sleep(.5)
    row = json.load(urlopen(base+'history/'+pid)).get(pid)
    if row:
        if '4' not in row['outputs']:
            raise RuntimeError(row['status']['status_str'])
        assert row['outputs']['5']['result'][0]=='Tan-fitted.glb'
        assert urlopen(base+'leo/Tan-fitted.glb').read()==Path('Tan-fitted.glb').read_bytes()
        result = row['outputs']['4']['performance'][0]
        audio = base64.b64decode(result.pop('audio'))
        assert audio[:4]==b'RIFF' and len(audio)>1000 and result['text']
        print(result,len(audio),round(time.monotonic()-start,1))
        break
else:
    raise TimeoutError()
