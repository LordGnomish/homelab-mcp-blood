#!/usr/bin/env python3
"""Independent strict full semantic process gate + raw framing tests; no networking."""
from pathlib import Path
import json,math,runpy,subprocess,sys
root=Path(__file__).resolve().parent
exe=Path(sys.argv[1]).resolve()
rows=json.loads((root/'shared-vectors.json').read_text());generated=runpy.run_path(str(root/'conformance.py'))['E']
def equal(a,b):
    if type(a) in (int,float) and type(b) in (int,float):
        return math.isfinite(a) and math.isfinite(b) and a==b
    if type(a) is not type(b):return False
    if type(a)is dict:return set(a)==set(b) and all(equal(a[k],b[k]) for k in a)
    if type(a)is list:return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    return a==b
assert equal(rows,generated) and len(rows)==21
assert len({r['name'] for r in rows})==21
wire=lambda v:json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()
raw=b''.join(wire(r['request'])+b'\n' for r in rows)
p=subprocess.run([str(exe)],input=raw,capture_output=True,timeout=25,check=True,env={'LANG':'C.UTF-8'});assert not p.stderr
outs=[json.loads(line) for line in p.stdout.splitlines()];assert len(outs)==len(rows)
for r,out in zip(rows,outs):assert equal(out,r['expected']),(r['name'],out,r['expected'])
success=sum('legacy' in r for r in outs);assert success==11
print(json.dumps({'total':21,'pass':21,'projections':success,'denials':21-success,'failures':[]}))
BAD={'error':'validation'};MAL={'error':'malformed'}
valid=next(r for r in rows if r['name']=='missing_metrics');V=wire(valid['request']);GOOD=valid['expected']
# independent invalid frame and bounds cases; final valid frame confirms resynchronization.
q=valid['request'];many={'tool':'get_energy_summary','arguments':{},'fixture':{'method':'GET','path':'/api/state','status':200,'response_body':{'loadpoints':[],'nested':{f'x{i}':0 for i in range(129)}}}}
a={'tool':'get_energy_summary','arguments':{},'fixture':{'method':'GET','path':'/api/state','status':200,'response_body':{'loadpoints':[{}]*513}}}
v=0
for _ in range(20):v={'x':v}
d={'tool':'get_energy_summary','arguments':{},'fixture':{'method':'GET','path':'/api/state','status':200,'response_body':{'loadpoints':[],'nested':v}}}
cases=[(b'{',MAL),(b'\xff',MAL),(b'{"tool":"get_energy_summary","tool":"set_mode","arguments":{},"fixture":{}}',BAD),(b'{"tool":"get_energy_summary","arguments":{"x":1,"\\u0078":2},"fixture":{}}',BAD),(wire(many),BAD),(wire(a),BAD),(wire(d),MAL),(b'x'*65537,MAL),(V,GOOD)]
p=subprocess.run([str(exe)],input=b'\n'.join(x for x,_ in cases)+b'\n'+V,capture_output=True,timeout=10,check=True,env={'LANG':'C.UTF-8'});assert not p.stderr
r=[json.loads(line) for line in p.stdout.splitlines()];expected=[v for _,v in cases]+[MAL];assert equal(r,expected),(r,expected)
print(json.dumps({'framing_total':10,'framing_pass':10,'invalid_frames':9,'resync_projection':1,'failures':[]}))
