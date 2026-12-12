"""Container-only text. NEVER import or run on the host.

Bootstrap supplies unchanged check_event and fixed_cli_inputs (input data only).
"""
import argparse
import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import uuid


def task_manager_cli_worker(request):
    if sys.platform != 'linux' or os.getuid() != 65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Restricted Linux container required')
    hashes = {'storage.py': '0859fd40dba21ab775ecc5bca5cc6b60707307dd84ffe027f71b181ea612fe02',
              'main.py': '1b4758c489f09247d3ca1217271eae57653cc0616d1460ffc95cab3313d92d0c'}
    if (type(request) is not dict or set(request) != {'version','profile','request_id','case_id','sources','source_hashes','fixture_b64','commands'}
            or type(request['version']) is not int or request['version'] != 1
            or request['profile'] != 'reviewed-task-manager-cli-v1'
            or type(request['request_id']) is not str or len(request['request_id']) != 32
            or any(c not in '0123456789abcdef' for c in request['request_id'])
            or request['source_hashes'] != hashes or type(request['sources']) is not dict
            or set(request['sources']) != set(hashes)):
        raise ValueError('Fixed CLI request/schema mismatch')
    for name, expected in hashes.items():
        text = request['sources'][name]
        if type(text) is not str or len(text.encode()) > 100000 or hashlib.sha256(text.encode()).hexdigest() != expected:
            raise ValueError('Reviewed source identity mismatch')
    fixed = fixed_cli_inputs().get(request['case_id'])
    if fixed is None or request['commands'] != fixed['commands'] or request['fixture_b64'] != fixed['fixture_b64']:
        raise ValueError('Fixed CLI arguments/fixture mismatch')
    initial = None if fixed['fixture_b64'] is None else base64.b64decode(fixed['fixture_b64'],validate=True)
    # Only trusted bootstrap runs before this point. No candidate import yet.
    argparse.ArgumentParser(description='Trusted stdlib initialization only')
    root = os.path.realpath(tempfile.mkdtemp(prefix='alfha-cli-',dir='/tmp'))
    target = Path(root) / 'tasks.json'
    os.chdir(root)
    if initial is not None:
        target.write_bytes(initial)
    def audit(event,args):
        check_event(event,args,root,os.path.realpath)
    sys.addaudithook(audit)
    storage = types.ModuleType('storage')
    storage.__file__ = '<reviewed_storage>'
    exec(compile(request['sources']['storage.py'],'<reviewed_storage>','exec'),storage.__dict__,storage.__dict__)
    sys.modules['storage'] = storage
    cli = types.ModuleType('reviewed_main')
    cli.__file__ = '<reviewed_main>'
    exec(compile(request['sources']['main.py'],'<reviewed_main>','exec'),cli.__dict__,cli.__dict__)
    # No module guard, import discovery, subprocess or caller-selected file path.
    remaining = [8192]
    class BoundedCapture(io.StringIO):
        def write(self,text):
            size = len(text.encode('utf-8'))
            if size > remaining[0]:
                raise ValueError('CLI output limit')
            remaining[0] -= size
            return super().write(text)
    rows = []
    for command in fixed['commands']:
        stdout, stderr = BoundedCapture(), BoundedCapture()
        returned = None
        error = None
        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                returned = cli.main(['--file', str(target), *command])
        except BaseException as exc:
            error = type(exc).__name__[:80]
        if returned is not None and type(returned) is not int:
            raise ValueError('Unexpected CLI return type')
        exists = target.exists()
        data = target.read_bytes() if exists else None
        if data is not None and len(data) > 16384:
            raise ValueError('Storage observation limit')
        rows.append({'return_code':returned,'stdout':stdout.getvalue(),'stderr':stderr.getvalue(),
                     'error':error,'exists':exists,
                     'data_b64':None if data is None else base64.b64encode(data).decode('ascii')})
    frame = {'version':1,'profile':request['profile'],'request_id':request['request_id'],
             'case_id':request['case_id'],'source_hashes':hashes,'observations':rows,
             'entries':sorted(os.listdir(root))}
    text = json.dumps(frame,allow_nan=False,separators=(',',':')) + '\n'
    if len(text.encode()) > 65536:
        raise ValueError('Frame output limit')
    sys.stdout.write(text)
    sys.stdout.flush()
