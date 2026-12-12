"""Container-only source, read as text by host. NEVER import/run on Windows.

Trusted bootstrap supplies check_event. Only hash-reviewed code can be loaded.
No expected answers or host paths occur in the request.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import uuid


def task_manager_worker(request):
    if sys.platform!='linux' or os.getuid()!=65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Restricted Linux container required')
    if (type(request) is not dict or set(request)!={'version','profile','request_id','case_id','source','source_sha256','fixture_b64','ids'}
            or type(request['version']) is not int or request['version']!=1
            or request['profile']!='reviewed-task-manager-v1'
            or request['source_sha256']!='0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02'
            or type(request['source']) is not str or len(request['source'].encode())>100000
            or hashlib.sha256(request['source'].encode()).hexdigest()!=request['source_sha256']):
        raise ValueError('Reviewed source identity mismatch')
    if (type(request['ids']) is not list or not 1<=len(request['ids'])<=3
            or any(type(value) is not str or len(value)>100 for value in request['ids'])
            or type(request['request_id']) is not str or len(request['request_id'])!=32):
        raise ValueError('Invalid fixed request')
    fixture=request['fixture_b64']
    initial=None if fixture is None else base64.b64decode(fixture,validate=True)
    if initial is not None and len(initial)>16384:raise ValueError('Fixture limit')
    # Container-local scratch only. Container destruction owns final cleanup;
    # do not scan/delete external directories or invoke candidate cleanup hooks.
    root=os.path.realpath(tempfile.mkdtemp(prefix='alfha-tm-',dir='/tmp'))
    target=Path(root)/'tasks.json'
    os.chdir(root)
    if initial is not None:target.write_bytes(initial)
    def audit(event,args):check_event(event,args,root,os.path.realpath)
    sys.addaudithook(audit)
    namespace={'__name__':'reviewed_storage','__file__':'<reviewed_storage>'}
    # Exact, reviewed whole-module source only; not arbitrary AST-approved code.
    exec(compile(request['source'],'<reviewed_storage>','exec'),namespace,namespace)
    observations=[]
    for task_id in request['ids']:
        returned=None;error=None
        try:returned=namespace['complete_task'](target,task_id)
        except BaseException as exc:
            error='ValueError' if isinstance(exc,ValueError) else type(exc).__name__[:80]
        if returned is not None and type(returned) is not bool:raise ValueError('Unexpected return type')
        exists=target.exists()
        data=target.read_bytes() if exists else None
        if data is not None and len(data)>16384:raise ValueError('Observation limit')
        observations.append({'returned':returned,'error':error,'exists':exists,
            'data_b64':None if data is None else base64.b64encode(data).decode('ascii')})
    entries=sorted(os.listdir(root))
    frame={'version':1,'profile':request['profile'],'request_id':request['request_id'],
        'case_id':request['case_id'],'source_sha256':request['source_sha256'],
        'observations':observations,'entries':entries}
    sys.stdout.write(json.dumps(frame,allow_nan=False,separators=(',',':'))+'\n')
    sys.stdout.flush()
