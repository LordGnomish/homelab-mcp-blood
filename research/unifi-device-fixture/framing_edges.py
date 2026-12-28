#!/usr/bin/env python3
"""Independent actual process invalid-frame cases; zero real socket/provider activity."""
import json,subprocess,sys
from pathlib import Path
exe=Path(sys.argv[1]).resolve();root=Path(__file__).resolve().parent
rows=json.loads((root/'shared-vectors.json').read_text());seed=next(r for r in rows if r['name']=='exact_public_default_site_seed');V=json.dumps(seed['request'],separators=(',',':')).encode();GOOD=seed['expected'];BAD={'calls':[],'answer':{'error':'validation'}};MAL={'calls':[],'answer':{'error':'malformed'}}
def req(body):return json.dumps({'tool':'get_device_details','arguments':{'device_id':'dev-001'},'fixture':{'default_site_id':'site-default-001','sites':None,'device':{'status':200,'body':body}}},separators=(',',':')).encode()
v=0
for _ in range(20):v={'x':v}
cases=[(b'{',MAL),(b'\xff',MAL),(b'{"tool":"get_device_details","tool":"update_switch_port","arguments":{},"fixture":{}}',BAD),(b'{"tool":"get_device_details","arguments":{"device_id":"dev-001","\\u0064evice_id":"other"},"fixture":{}}',BAD),(req({'id':'dev-001','unknown':{f'x{i}':0 for i in range(129)}}),BAD),(req({'id':'dev-001','unknown':[0]*513}),BAD),(req({'id':'dev-001','unknown':v}),MAL),(b'x'*65537,MAL),(V,GOOD)]
p=subprocess.run([str(exe)],input=b'\n'.join(x for x,_ in cases)+b'\n'+V,capture_output=True,timeout=10,check=True,env={'LANG':'C.UTF-8'});assert not p.stderr
actual=[json.loads(line) for line in p.stdout.splitlines()];expected=[v for _,v in cases]+[MAL];assert actual==expected,(actual,expected)
print(json.dumps({'framing_total':10,'framing_pass':10,'invalid_frames_no_calls':9,'resync_projection':1,'failures':[]}))
