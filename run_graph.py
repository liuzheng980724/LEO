import json,sys,time,urllib.request as u,urllib.error
from pathlib import Path
name=sys.argv[1]
url='http://127.0.0.1:8200/'
graph=json.loads(Path('workflows/'+name+'.api.json').read_text())
try:
    req=u.Request(url+'prompt',json.dumps({'prompt':graph}).encode(),{'Content-Type':'application/json'})
    pid=json.load(u.urlopen(req))['prompt_id']
except urllib.error.HTTPError as e:
    print(e.read().decode()[:2000]);raise
print(pid,flush=True)
while True:
    row=json.load(u.urlopen(url+'history/'+pid)).get(pid)
    if row:
        print(row['status']['status_str'],str(row['outputs'])[:550])
        if row['status']['status_str']!='success':
            print(str(row['status']['messages'][-1])[:1200]);sys.exit(1)
        break
    time.sleep(2)
