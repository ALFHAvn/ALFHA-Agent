"""Trusted paired observer; read as text, never imported/executed on the host."""
def summary_main(request):
    if sys.platform != 'linux' or os.getuid() != 65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Restricted Docker worker required')
    if hashlib.sha256(request['source'].encode()).hexdigest() != SUMMARY_FUNCTION_HASH:
        raise ValueError('Summary source binding mismatch')
    if not validate_source(request['source'], worker_task_contract(request))['static_policy_passed']:
        raise ValueError('Summary policy rejected')

    def emit(frame):
        sys.stdout.write(json.dumps(frame, allow_nan=False) + '\n')
        sys.stdout.flush()

    emit({'kind': 'start', 'version': 1, 'request_id': request['request_id'], 'task_id': request['task_id']})
    try:
        code = compile(request['source'], '<candidate>', 'exec')
    except BaseException as exc:
        emit({'kind': 'job_error', 'error': type(exc).__name__ + ': ' + str(exc)[:512]})
        return
    for index, vector in enumerate(request['vectors']):
        emit({'kind': 'vector_start', 'index': index})
        row = {'kind': 'vector_result', 'index': index, 'status': 'runtime_error',
               'calls': [], 'new_dict': False, 'error': None}
        namespace = {'__builtins__': {name: getattr(builtins, name) for name in PURE_CALLS}}
        try:
            exec(code, namespace, namespace)
            references = []
            for _ in range(2):
                args = json.loads(json.dumps(vector['args'], allow_nan=False))
                value = namespace[request['function']](*args)
                references.append(value)
                # Snapshot before the next call, retain actual references for identity.
                row['calls'].append({'value': _plain(value), 'args_after': _plain(args)})
            row.update(status='returned', new_dict=all(type(v) is dict for v in references)
                       and references[0] is not references[1])
        except BaseException as exc:
            row['error'] = type(exc).__name__ + ': ' + str(exc)[:512]
        emit(row)
    emit({'kind': 'end', 'count': len(request['vectors'])})
