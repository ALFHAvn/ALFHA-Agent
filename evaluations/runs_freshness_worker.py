"""Container-only trusted observer. Host reads text; NEVER import/run on Windows."""
import builtins
import json
import math
import os
import sys


def runs_worker(request_json):
    if sys.platform != 'linux' or os.getuid() != 65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Restricted non-root Linux container required')
    request = json.loads(request_json)
    if (type(request) is not dict or set(request) != {'version', 'profile', 'request_id',
            'module_sha256', 'source_sha256', 'source', 'vectors'}
            or type(request['version']) is not int or request['version'] != 1
            or request['profile'] != RUNS_PROFILE or request['module_sha256'] != MODULE_SHA256
            or request['source_sha256'] != FUNCTION_SHA256 or type(request['source']) is not str
            or hashlib.sha256(request['source'].encode()).hexdigest() != FUNCTION_SHA256
            or type(request['request_id']) is not str or len(request['request_id']) != 32
            or json.dumps(request['vectors'], sort_keys=True, allow_nan=False) != json.dumps(FIXED_INPUTS, sort_keys=True, allow_nan=False)):
        raise ValueError('Fixed encoder request mismatch')
    checks = validate_source(request['source'], {'function': 'encode_runs', 'parameters': ['values']})
    if not checks['static_policy_passed']:
        raise ValueError('Existing pure-function policy rejected source')
    code = compile(request['source'], '<exact-reviewed-encoder>', 'exec')
    safe_builtins = {name: getattr(builtins, name) for name in PURE_CALLS}
    rows = []
    for index, vector in enumerate(request['vectors']):
        args = json.loads(json.dumps(vector['args'], allow_nan=False))
        namespace = {'__builtins__': safe_builtins.copy()}
        row = {'index': index, 'status': 'runtime_error', 'calls_attempted': 0, 'error': None,
               'first_before': None, 'first_after': None, 'second': None,
               'args_after_first': None, 'args_after_second': None,
               'types_ok': False, 'outer_fresh': False, 'pairs_unique': False, 'pairs_disjoint': False}
        try:
            exec(code, namespace, namespace)
            function = namespace['encode_runs']
            row['calls_attempted'] = 1
            first = function(*args)
            row['first_before'] = _plain(first)
            row['args_after_first'] = _plain(args)
            row['calls_attempted'] = 2
            second = function(*args)
            row['first_after'], row['second'] = _plain(first), _plain(second)
            row['args_after_second'] = _plain(args)
            row.update(identity_observations(first, second, args[0]))
            row['status'] = 'returned'
        except BaseException as exc:
            row['error'] = type(exc).__name__ + ': ' + str(exc)[:400]
        rows.append(row)
    frame = {'version': 1, 'profile': request['profile'], 'request_id': request['request_id'],
             'module_sha256': request['module_sha256'], 'source_sha256': request['source_sha256'], 'rows': rows}
    sys.stdout.write(json.dumps(frame, allow_nan=False, separators=(',', ':')) + '\n')
    sys.stdout.flush()
