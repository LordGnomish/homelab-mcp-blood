#!/usr/bin/env python3
"""Independent actual process invalid frames and bounded synthetic row projection cases."""
import json,subprocess,sys
from pathlib import Path
exe=Path(sys.argv[1]).resolve();root=Path(__file__).resolve().parent
rows=json.loads((root/'shared-vectors.json').read_text());seed=next(r for r in rows if r['name']=='exact_public_seed');V=json.dumps(seed['request'],separators=(',',':')).encode();GOOD=seed['expected'];BAD={'error':'validation'};MAL={'error':'malformed'}
def req(row):return json.dumps({'tool':'get_car_status','arguments':{'car_id':1},'fixture':{'query':'get_car_status_v1','bind_car_id':1,'row':row}},separators=(',',':')).encode()
v=0
for _ in range(20):v={'x':v}
cases=[(b'{',MAL),(b'\xff',MAL),(b'{"tool":"get_car_status","tool":"wake_car","arguments":{},"fixture":{}}',BAD),(b'{"tool":"get_car_status","arguments":{"car_id":1,"\\u0063ar_id":1},"fixture":{}}',BAD),(req({'id':1,'unknown':{f'x{i}':0 for i in range(129)}}),BAD),(req({'id':1,'unknown':[0]*513}),BAD),(req({'id':1,'unknown':v}),MAL),(b'x'*65537,MAL),(V,GOOD)]
p=subprocess.run([str(exe)],input=b'\n'.join(x for x,_ in cases)+b'\n'+V,capture_output=True,timeout=10,check=True,env={'LANG':'C.UTF-8'});assert not p.stderr
actual=[json.loads(line) for line in p.stdout.splitlines()];expected=[v for _,v in cases]+[MAL];assert actual==expected,(actual,expected)
print(json.dumps({'framing_total':10,'framing_pass':10,'invalid_frames':9,'resync_projection':1,'failures':[]}))
