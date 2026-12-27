#!/usr/bin/env python3
"""Independent actual process invalid-frame/no-receipt cases; no provider/network."""
from pathlib import Path
import json,subprocess,sys
exe=Path(sys.argv[1]).resolve();valid={'tool':'get_state','arguments':{'entity_id':'light.fixture'},'fixture':{'entity_id':'light.fixture','state':0}}
wire=lambda x:json.dumps(x,separators=(',',':')).encode()
V=wire(valid); good={'call':{'method':'GET','path':'/api/states/light.fixture'},'answer':{'result':{'entity_id':'light.fixture','state':0}}}
BAD={'error':'validation'}; MAL={'error':'malformed'}
q=valid.copy();q['fixture']={'entity_id':'light.fixture','attributes':{f'x{i}':0 for i in range(129)}}
a=valid.copy();a['fixture']={'entity_id':'light.fixture','attributes':{'a':[0]*513}}
d=valid.copy();v=0
for _ in range(20):v={'x':v}
d['fixture']=v
cases=[(b'{',MAL),(b'\xff',MAL),(b'{"tool":"get_state","tool":"call_service","arguments":{},"fixture":{}}',BAD),(b'{"tool":"get_state","arguments":{"entity_id":"light.fixture","entity_id":"light.duplicate"},"fixture":{}}',BAD),(b'{"tool":"get_state","arguments":{"entity_id":"light.fixture"},"fixture":{"attributes":{"x":1,"\\u0078":2}}}',BAD),(wire(q),BAD),(wire(a),BAD),(wire(d),MAL),(b'x'*65537,MAL),(V,good)]
p=subprocess.run([str(exe)],input=b'\n'.join(x for x,_ in cases)+b'\n'+V,capture_output=True,timeout=10,env={'LANG':'C.UTF-8'});assert p.returncode==0 and not p.stderr,(p.returncode,p.stderr)
r=[json.loads(line) for line in p.stdout.splitlines()];expected=[v for _,v in cases]+[MAL];assert r==expected,(r,expected)
print(json.dumps({'total':len(expected),'pass':len(expected),'invalid_no_receipt':sum('call' not in x for x in r),'resync_valid_get_receipts':sum('call' in x for x in r),'failures':[]}))
