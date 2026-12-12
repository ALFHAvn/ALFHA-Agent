"""Trusted paired observer source; NEVER imported or executed on the host."""
def allocator_main(request):
    if sys.platform != 'linux' or os.getuid()!=65534 or not os.path.exists('/.dockerenv'):
        raise RuntimeError('Restricted Docker worker required')
    if (request['function']!='allocate_capacity' or request['parameters']!=['capacities','demand']
            or request['task_id']!='exact_capacity_allocator_v1'
            or hashlib.sha256(request['source'].encode()).hexdigest()!=ALLOCATOR_SOURCE_HASH
            or hashlib.sha256(json.dumps(request['vectors'],sort_keys=True,
                separators=(',',':')).encode()).hexdigest()!=ALLOCATOR_ARGS_HASH
            or not validate_source(request['source'],worker_task_contract(request))['static_policy_passed']):
        raise ValueError('Allocator worker binding/policy mismatch')

    def emit(frame):
        sys.stdout.write(json.dumps(frame,allow_nan=False)+'\n')
        sys.stdout.flush()

    emit({'kind':'start','version':1,'request_id':request['request_id'],'task_id':request['task_id']})
    code=compile(request['source'],'<candidate>','exec')
    for index,vector in enumerate(request['vectors']):
        emit({'kind':'vector_start','index':index})
        row={'kind':'vector_result','index':index,'status':'runtime_error','calls':[],
             'new_dict':False,'new_allocations':False,'error':None}
        namespace={'__builtins__':{name:getattr(builtins,name) for name in PURE_CALLS}}
        try:
            exec(code,namespace,namespace)
            references=[]; inputs=[]
            for _ in range(2):
                args=json.loads(json.dumps(vector['args'],allow_nan=False))
                inputs.append(args[0])
                value=namespace['allocate_capacity'](*args)
                references.append(value)
                row['calls'].append({'value':_plain(value),'args_after':_plain(args)})
            dictionaries=all(type(v) is dict for v in references)
            lists=dictionaries and all(type(v.get('allocations')) is list for v in references)
            row.update(status='returned',new_dict=dictionaries and references[0] is not references[1],
                new_allocations=lists and references[0]['allocations'] is not references[1]['allocations']
                    and all(v['allocations'] is not source for v in references for source in inputs))
        except BaseException as exc:
            row['error']=type(exc).__name__+': '+str(exc)[:512]
        emit(row)
        if row['status']=='runtime_error':
            emit({'kind':'end','count':index+1})
            return  # No further candidate calls after a runtime failure.
    emit({'kind':'end','count':len(request['vectors'])})
