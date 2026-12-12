"""Trusted static test-contract diagnostics. Never imports or executes source."""
import ast
import copy
import hashlib


def unittest_scaffolding_contract(baseline_source, actual_source, filename, *, allowed_import_additions=()):
    """Opt-in append-only unittest structure check, not behavior or execution safety.

    Existing module statements/classes/methods must remain structurally identical.
    Only new test methods appended to existing classes and explicit from-import
    additions are permitted. Comments/formatting are outside AST equality.
    """
    result = {'status':'unavailable','passed':False,'filename':filename,'diagnostics':[],
              'scope':'Baseline scaffolding preservation only; new tests/implementation unverified',
              'functional_correctness':'not_verified'}
    try:
        allowed=set()
        if not isinstance(allowed_import_additions,(tuple,list)):
            raise ValueError('Require explicit module/name import pairs')
        for pair in allowed_import_additions:
            if (not isinstance(pair,(tuple,list)) or len(pair)!=2 or
                    any(not isinstance(value,str) for value in pair) or
                    not pair[1].isidentifier() or not all(p.isidentifier() for p in pair[0].split('.'))):
                raise ValueError('Invalid allowed import addition')
            if tuple(pair) in allowed:raise ValueError('Duplicate allowed import addition')
            allowed.add(tuple(pair))
        result['allowed_import_additions']=[list(p) for p in sorted(allowed)]
        for field,text in (('baseline',baseline_source),('candidate',actual_source)):
            if not isinstance(text,str) or len(text.encode())>256000:
                raise ValueError(field+' source missing or exceeds 256000-byte limit')
        baseline=ast.parse(baseline_source)
        if sum(1 for _ in ast.walk(baseline))>10000:raise ValueError('Baseline AST limit exceeded')
        classes={n.name:n for n in baseline.body if isinstance(n,ast.ClassDef)}
        baseline_tests=[n.name for cls in classes.values() for n in cls.body
                        if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]
        if not baseline_tests:raise ValueError('Require existing unittest-style class tests')
        result.update(baseline_test_count=len(baseline_tests),
            baseline_sha256=hashlib.sha256(baseline_source.encode()).hexdigest(),
            candidate_sha256=hashlib.sha256(actual_source.encode()).hexdigest())
        try:actual=ast.parse(actual_source)
        except (SyntaxError,ValueError,TypeError,RecursionError) as exc:
            result.update(status='failed_preservation',diagnostics=[{'code':'candidate_parse_error',
                'message':type(exc).__name__+': '+str(exc)}])
            return result
        if sum(1 for _ in ast.walk(actual))>10000:raise ValueError('Candidate AST limit exceeded')
        normalized=copy.deepcopy(actual)
        original_aliases={(n.module,a.name,a.asname) for n in baseline.body
                          if isinstance(n,ast.ImportFrom) and n.level==0 for a in n.names}
        protected=set()
        for node in baseline.body:
            if isinstance(node,(ast.Import,ast.ImportFrom)):
                protected.update(a.asname or (a.name.split('.')[0] if isinstance(node,ast.Import) else a.name)
                                 for a in node.names)
            elif isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                protected.add(node.name)
            elif isinstance(node,(ast.Assign,ast.AnnAssign)):
                protected.update(n.id for n in ast.walk(node) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store))
        if any(name in protected and (module,name,None) not in original_aliases for module,name in allowed):
            raise ValueError('Allowed import would rebind an existing baseline name')
        kept=[];seen_additions=set()
        for node in normalized.body:
            if isinstance(node,ast.ImportFrom) and node.level==0:
                aliases=[]
                for alias in node.names:
                    pair=(node.module,alias.name)
                    if alias.asname is None and pair in allowed and (node.module,alias.name,None) not in original_aliases:
                        if pair in seen_additions:
                            result['diagnostics'].append({'code':'duplicate_added_import','name':alias.name})
                        seen_additions.add(pair)
                    else:aliases.append(alias)
                node.names=aliases
                if not aliases:continue
            kept.append(node)
        normalized.body=kept
        added=[]
        for name,old in classes.items():
            matches=[n for n in normalized.body if isinstance(n,ast.ClassDef) and n.name==name]
            if len(matches)!=1:
                result['diagnostics'].append({'code':'missing_or_duplicate_test_class','class':name})
                continue
            target=matches[0]
            if [ast.dump(n) for n in target.body[:len(old.body)]] != [ast.dump(n) for n in old.body]:
                result['diagnostics'].append({'code':'baseline_class_body_changed','class':name,
                    'message':'Preserve existing setup, tests and their order; append new test methods afterward.'})
            names=[n.name for n in target.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
            if len(names)!=len(set(names)):
                result['diagnostics'].append({'code':'duplicate_test_method','class':name})
            for node in target.body[len(old.body):]:
                if not isinstance(node,ast.FunctionDef) or not node.name.startswith('test_') or node.decorator_list:
                    result['diagnostics'].append({'code':'unsupported_class_addition','class':name})
                else:added.append(name+'.'+node.name)
            target.body=target.body[:len(old.body)]
        if ast.dump(normalized)!=ast.dump(baseline):
            result['diagnostics'].append({'code':'baseline_module_scaffolding_changed',
                'message':'Preserve baseline imports, classes/setup, tests and module guard; only explicitly allowed additions may differ.'})
        result.update(status='passed_preservation' if not result['diagnostics'] else 'failed_preservation',
                      passed=not result['diagnostics'],added_test_methods=added)
    except (ValueError,TypeError,UnicodeError,RecursionError,SyntaxError) as exc:
        result['diagnostics'].append({'code':'unavailable_contract_evidence','message':type(exc).__name__+': '+str(exc)})
    return result


def test_contract(expected_source, actual_source, filename):
    """Explain the existing whole-AST equality rule; do not replace that rule."""
    expected = ast.parse(expected_source)
    try:
        actual = ast.parse(actual_source)
    except (SyntaxError, ValueError, TypeError, RecursionError) as exc:
        return {'status': 'failed', 'passed': False, 'diagnostics': [
            {'code': 'test_parse_error', 'filename': filename,
             'message': f'{filename}: test source cannot be parsed: {type(exc).__name__}'}]}
    equal = ast.dump(expected) == ast.dump(actual)
    diagnostics = []
    actual_functions = {}
    for node in actual.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual_functions.setdefault(node.name, []).append(node)
    for function in expected.body:
        if not isinstance(function, ast.FunctionDef):
            continue
        matches = actual_functions.get(function.name, [])
        if len(matches) != 1:
            diagnostics.append({'code': 'missing_test_function' if not matches else 'duplicate_test_function',
                'filename': filename, 'function': function.name,
                'message': f'{filename}: require exactly one {function.name} test function; found {len(matches)}.'})
            continue
        target = matches[0]
        required = [node for node in function.body if isinstance(node, ast.Assert)]
        observed = [node for node in target.body if isinstance(node, ast.Assert)]
        used = set()
        for index, assertion in enumerate(required):
            key = ast.dump(assertion)
            if index < len(observed) and ast.dump(observed[index]) == key:
                used.add(index)
                continue
            found = next((i for i, node in enumerate(observed) if i not in used and ast.dump(node) == key), None)
            expected_text = ast.unparse(assertion)
            if found is not None:
                used.add(found)
                code = 'assertion_order_mismatch'
                message = f'Expected assertion {index+1} in required order: {expected_text}.'
                actual_text = ast.unparse(observed[index]) if index < len(observed) else None
            else:
                # Same operands make an operator substitution unambiguous.
                test = assertion.test
                wrong = next((node for node in observed if isinstance(test, ast.Compare) and
                    isinstance(node.test, ast.Compare) and
                    ast.dump(test.left) == ast.dump(node.test.left) and
                    [ast.dump(x) for x in test.comparators] == [ast.dump(x) for x in node.test.comparators] and
                    [type(x) for x in test.ops] != [type(x) for x in node.test.ops]), None)
                actual_text = ast.unparse(wrong) if wrong is not None else None
                code = 'assertion_operator_mismatch' if wrong is not None else 'missing_assertion'
                message = f'Require {expected_text}; found {actual_text}.' if wrong is not None else f'Missing required assertion: {expected_text}.'
                if wrong is not None and any(isinstance(op, ast.IsNot) for op in test.ops):
                    message += ' Use is not for object identity; != compares values and does not prove a fresh object.'
            diagnostics.append({'code': code, 'filename': filename, 'function': function.name,
                'assertion_index': index+1, 'expected': expected_text, 'actual': actual_text,
                'message': f'{filename} / {function.name}: {message}'})
    if not equal:
        diagnostics.append({'code': 'test_ast_contract_mismatch', 'filename': filename,
            'message': f'{filename}: full test AST differs from the required contract; preserve imports, assignments, assertion order and operators; remove unsupported extra code.'})
    return {'status': 'passed' if equal else 'failed', 'passed': equal, 'diagnostics': diagnostics}
