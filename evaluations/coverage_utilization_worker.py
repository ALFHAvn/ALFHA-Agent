"""Trusted container-only driver. The host assembles this source as text."""

import ast

def _pipeline_body(source):
    tree = ast.parse(source)
    imports = []
    for statement in tree.body[:3]:
        if not isinstance(statement, ast.ImportFrom) or statement.level:
            raise ValueError('Unexpected pipeline imports')
        imports.append((statement.module, [(name.name, name.asname) for name in statement.names]))
    if imports != [
        ('coverage_windows', [('summarize_coverage', None)]),
        ('window_clip', [('clip_windows', None)]),
        ('window_metrics', [('summarize_usage', None)]),
    ] or len(tree.body) != 4 or not isinstance(tree.body[3], ast.FunctionDef):
        raise ValueError('Unexpected pipeline boundary')
    # Inject only the three reviewed functions into the trusted pipeline.
    # Candidate namespaces never receive these bindings or import machinery.
    return ast.Module(body=tree.body[3:], type_ignores=[])


def _fresh_windows(windows, retained):
    if type(windows) is not list or len(windows) > 4096:
        return False
    if any(type(pair) is not list or len(pair) != 2 for pair in windows):
        return False
    output_ids = [id(item) for item in (windows, *windows)]
    return len(set(output_ids)) == len(output_ids) and set(output_ids).isdisjoint(
        id(item) for item in retained
    )


def _pipeline_observation(args, loaded, pipeline):
    observations = {}

    def clip(intervals, start, end):
        retained = input_containers([intervals])
        value = loaded['clip_windows'](intervals, start, end)
        observations['clipped_fresh'] = _fresh_windows(value, retained)
        observations['clipped'] = _plain(value)
        return value

    def metrics(summary, start, end):
        retained = input_containers([summary])
        observations['summary_before'] = _plain(summary)
        value = loaded['summarize_usage'](summary, start, end)
        observations['summary_after'] = _plain(summary)
        observations['metrics_fresh'] = type(value) is dict and all(value is not item for item in retained)
        return value

    context = {'__builtins__': {}, 'clip_windows': clip, 'summarize_usage': metrics,
               'summarize_coverage': loaded['summarize_coverage']}
    exec(pipeline, context, context)
    return {'report': context['usage_report'](*args), **observations}


def _utilization_worker(request_json):
    if sys.platform != 'linux' or os.getuid() != 65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Worker requires the restricted non-root Linux container')
    request = json.loads(request_json)
    if (set(request) != {'version', 'request_id', 'task_id', 'sources', 'vectors'}
            or type(request['version']) is not int or request['version'] != 1
            or request['task_id'] != 'exact_coverage_utilization_v1'
            or set(request['sources']) != set(UTILIZATION_HASHES)
            or len(request['vectors']) != 9):
        raise ValueError('Invalid utilization request')
    sources = request['sources']
    for filename, digest in UTILIZATION_HASHES.items():
        if type(sources[filename]) is not str or hashlib.sha256(sources[filename].encode()).hexdigest() != digest:
            raise ValueError('Utilization source identity mismatch')
    for filename, contract in UTILIZATION_CONTRACTS.items():
        if not validate_source(sources[filename], contract)['static_policy_passed']:
            raise ValueError('Worker rejected utilization function policy')

    def emit(frame):
        sys.stdout.write(json.dumps(frame, allow_nan=False, separators=(',', ':')) + '\n')
        sys.stdout.flush()

    emit({'kind': 'start', 'version': 1, 'request_id': request['request_id'], 'task_id': request['task_id']})
    try:
        functions = {
            contract['function']: compile(
                ast.fix_missing_locations(_GuardStrings().visit(ast.parse(sources[filename]))),
                filename, 'exec',
            )
            for filename, contract in UTILIZATION_CONTRACTS.items()
        }
        pipeline = compile(_pipeline_body(sources['window_report.py']), 'window_report.py', 'exec')
    except Exception as error:
        emit({'kind': 'job_error', 'error': type(error).__name__ + ': ' + str(error)[:512]})
        return

    safe_builtins = {name: getattr(builtins, name) for name in PURE_CALLS}
    for index, vector in enumerate(request['vectors']):
        emit({'kind': 'vector_start', 'index': index})
        args = json.loads(json.dumps(vector['args'], allow_nan=False))
        row = {'kind': 'vector_result', 'index': index, 'status': 'runtime_error',
               'value': None, 'args_after': None, 'new_list': False, 'error': None}
        try:
            loaded = {}
            for name, code in functions.items():
                namespace = {'__builtins__': safe_builtins.copy(), '__alfha_string_method__': _guard_string_method}
                exec(code, namespace, namespace)
                loaded[name] = namespace[name]
            observation = _pipeline_observation(args, loaded, pipeline)
        except Exception as error:
            row['error'] = type(error).__name__ + ': ' + str(error)[:512]
        else:
            try:
                row.update(status='returned', value=_plain(observation), args_after=_plain(args))
            except Exception as error:
                row.update(status='result_error', error=type(error).__name__ + ': ' + str(error)[:512])
        emit(row)
    emit({'kind': 'end', 'count': len(request['vectors'])})
