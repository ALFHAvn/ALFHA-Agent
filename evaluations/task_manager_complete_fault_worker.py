"""Trusted fixed save-failure observer text. NEVER import/run on the host."""
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import uuid


def complete_fault_worker(request):
    if sys.platform!='linux' or os.getuid()!=65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Restricted Linux container required')
    if (type(request) is not dict or set(request)!={'version','profile','request_id','case_id','sources','source_hashes','fixture_b64','commands'}
            or type(request['version']) is not int or request['version']!=1
            or request['profile']!=COMPLETE_PROFILE or request['source_hashes']!=COMPLETE_HASHES
            or request['case_id'] not in ('pending_save_failure','completed_must_not_save')
            or type(request['request_id']) is not str or len(request['request_id'])!=32
            or any(c not in '0123456789abcdef' for c in request['request_id'])
            or type(request['sources']) is not dict or set(request['sources'])!=set(COMPLETE_HASHES)):
        raise ValueError('Fixed completion fault request mismatch')
    for name,pin in COMPLETE_HASHES.items():
        text=request['sources'][name]
        if type(text) is not str or len(text.encode())>100000 or hashlib.sha256(text.encode()).hexdigest()!=pin:
            raise ValueError('Reviewed completion source hash mismatch')
    fixed=FIXED_FAULT_INPUT.get(request['case_id'])
    if fixed is None or request['commands']!=fixed['commands'] or request['fixture_b64']!=fixed['fixture_b64']:
        raise ValueError('Fixed completion fault inputs changed')
    initial=base64.b64decode(fixed['fixture_b64'],validate=True)
    root=os.path.realpath(tempfile.mkdtemp(prefix='alfha-tm-',dir='/tmp'))
    target=Path(root)/'tasks.json'
    os.chdir(root);target.write_bytes(initial)
    def audit(event,args):check_event(event,args,root,os.path.realpath)
    sys.addaudithook(audit)
    namespace={'__name__':'reviewed_storage','__file__':'<reviewed_storage>'}
    exec(compile(request['sources']['storage.py'],'<reviewed_storage>','exec'),namespace,namespace)
    failure=OSError('controlled save failure');attempts=[]
    def fail_save(path,tasks):
        if len(attempts)>=3:raise RuntimeError('Save attempt limit')
        attempts.append({'target_matches':os.path.realpath(path)==str(target),
                         'tasks':json.loads(json.dumps(tasks,allow_nan=False))})
        raise failure
    original=namespace['save_tasks'];namespace['save_tasks']=fail_save
    returned=None;error_type=None;error_message=None;same=False
    try:
        command=fixed['commands'][0]
        returned=namespace['complete_task'](target,command[1])
    except BaseException as exc:
        error_type=type(exc).__name__[:80];error_message=str(exc)[:1024];same=exc is failure
    finally:
        namespace['save_tasks']=original
    if returned is not None and type(returned) is not bool:raise ValueError('Unexpected completion return type')
    exists=target.exists();data=target.read_bytes() if exists else None
    if data is not None and len(data)>16384:raise ValueError('Storage observation limit')
    observation={'returned':returned,'exception_type':error_type,'exception_message':error_message,
                 'same_failure':same,'save_calls':attempts,'exists':exists,
                 'data_b64':None if data is None else base64.b64encode(data).decode('ascii')}
    frame={'version':1,'profile':COMPLETE_PROFILE,'request_id':request['request_id'],'case_id':request['case_id'],
           'source_hashes':COMPLETE_HASHES,'observation':observation,'entries':sorted(os.listdir(root))}
    text=json.dumps(frame,allow_nan=False,separators=(',',':'))+'\n'
    if len(text.encode())>65536:raise ValueError('Fault frame output limit')
    sys.stdout.write(text);sys.stdout.flush()
