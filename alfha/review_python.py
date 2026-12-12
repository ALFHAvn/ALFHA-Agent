"""Bounded retained-source parsing/compilation and advisories; no code execution."""
import ast
import builtins
from collections import Counter
import hashlib
import warnings

MAX_BYTES = 256_000
MAX_NODES = 10_000


def _compile_tree(tree):
    # No eval/exec/import, output file, or retained code object. Warnings must not
    # print candidate fragments to the terminal during a report inspection.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', SyntaxWarning)
        compile(tree, '<retained-python-snapshot>', 'exec', dont_inherit=True, optimize=0)



def _syntax_error(exc, text):
    """Bounded context from verified retained text, never SyntaxError.text or a path."""
    lines = text.split('\n')
    line = exc.lineno
    context = []
    if type(line) is int and 1 <= line <= len(lines):
        context = [{'line': i + 1, 'text': lines[i][:240],
                    'truncated': len(lines[i]) > 240}
                   for i in range(max(0, line - 2), min(len(lines), line + 1))]
    return {'type': type(exc).__name__, 'message': exc.msg, 'line': line,
            'column': exc.offset, 'end_line': exc.end_lineno, 'end_column': exc.end_offset,
            'source_context': context,
            'scope': 'Parser location only; root cause may be on a preceding line. No repair inferred.'}


def _region_shape_review(report, retained):
    """Explain recorded whole-function scope loss even when final AST parsing fails."""
    result = {'scope':'Saved region/snapshot consistency only; not source authenticity or authorization',
              'status':'not_selected', 'checked':[], 'notes':[], 'unavailable':[]}
    manifest = report.get('region_manifest')
    if manifest is None:
        return result
    result['status'] = 'compared_available_regions'
    if (not isinstance(manifest,dict) or not isinstance(manifest.get('regions'),dict)
            or not 1 <= len(manifest['regions']) <= 6):
        result.update(status='unavailable', unavailable=[{'reason':'Require one to six recorded regions'}])
        return result
    request = report.get('request')
    scope = request.get('authorized_files',{}) if isinstance(request,dict) else {}
    baselines = report.get('inspected_files')
    pins = manifest.get('file_hashes')
    for region in manifest['regions'].values():
        name = region.get('filename') if isinstance(region,dict) else None
        try:
            if (not isinstance(name,str) or not name.endswith('.py') or not isinstance(scope,dict)
                    or scope.get(name) != ['read','modify'] and scope.get(name) != ['modify','read']):
                raise ValueError('Region needs recorded Python read/modify scope')
            if not isinstance(baselines,dict) or not isinstance(pins,dict) or name not in retained:
                raise ValueError('Missing hash-checked candidate or baseline identity')
            baseline = baselines.get(name)
            if (not isinstance(baseline,str) or len(baseline.encode()) > MAX_BYTES
                    or hashlib.sha256(baseline.encode()).hexdigest() != pins.get(name)):
                raise ValueError('Baseline text/hash unavailable or inconsistent')
            lines = baseline.split('\n')
            start,end = region.get('start_line'),region.get('end_line')
            if type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(lines):
                raise ValueError('Invalid recorded region range')
            old = '\n'.join(lines[start-1:end])
            offset = sum(len(line)+1 for line in lines[:start-1])
            if (not old or baseline.count(old) != 1 or type(region.get('offset')) is not int
                    or region['offset'] != offset or region.get('old_lines') != lines[start-1:end]
                    or region.get('target_sha256') != hashlib.sha256(old.encode()).hexdigest()):
                raise ValueError('Region target/hash/offset inconsistent with baseline')
            tree = ast.parse(baseline)
            if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
                raise ValueError('Baseline exceeds advisory AST limit')
            matches = [node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))
                       and not node.decorator_list and node.lineno == start and node.end_lineno == end]
            if len(matches) != 1:
                continue  # Body-only, decorated, nested and broad selections are not inferred.
            function = matches[0]
            prefix,suffix = baseline[:offset],baseline[offset+len(old):]
            candidate = retained[name]
            if (len(candidate) < len(prefix)+len(suffix) or not candidate.startswith(prefix)
                    or not candidate.endswith(suffix)):
                raise ValueError('Candidate changed outside recorded region; replacement shape unknown')
            replacement = candidate[len(prefix):len(candidate)-len(suffix) if suffix else len(candidate)]
            result['checked'].append({'filename':name,'name':function.name,'start_line':start,'end_line':end})
            first = next((line for line in replacement.split('\n') if line.strip() and not line.lstrip().startswith('#')), '')
            try:
                changed = ast.parse(replacement)
                if sum(1 for _ in ast.walk(changed)) > MAX_NODES:
                    raise ValueError('Replacement exceeds advisory AST limit')
                definitions=[n for n in changed.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name == function.name]
                if definitions:
                    extras=[n for n in changed.body if n is not definitions[0]]
                    if extras:
                        result['notes'].append({'code':'whole_function_extra_module_statements',
                            'filename':name,'name':function.name,'line':start,
                            'selected_start_line':start,'selected_end_line':end,
                            'extra_statement_count':len(extras),
                            'extra_statements':[{'kind':type(n).__name__,'line':start+n.lineno-1} for n in extras[:20]],
                            'message':'The selected source is one whole function, but its replacement also introduces module-level statements. '
                                'Return only the requested function when that is the task contract; do not copy module context. '
                                'Added assignments can override existing bindings even when bytes outside the selected range are unchanged. '
                                'Review the extra statements against the owner requirements. No removal, repair or execution occurred; '
                                'this advisory alone does not establish task failure or correctness.'})
                    continue
            except SyntaxError:
                if first == lines[start-1] and first.startswith(('def ', 'async def ')):
                    result['unavailable'].append({'filename':name,
                        'reason':'Leading declaration matches baseline, but replacement syntax is invalid; '
                            'complete function structure cannot be verified. Do not infer a missing declaration.'})
                    continue
            indented = first.startswith((' ', '\t'))
            code = ('whole_function_definition_indented' if indented and first.lstrip().startswith(('def ','async def '))
                    else 'whole_function_body_fragment' if indented else 'whole_function_definition_missing')
            result['notes'].append({'code':code,'filename':name,'name':function.name,'line':start,
                'selected_start_line':start,'selected_end_line':end,
                'expected_declaration':ast.unparse(function).splitlines()[0][:500],
                'replacement_scope':'complete_module_function',
                'message':'The saved selected region contains the whole module-level function '+function.name+
                    ', including its definition. The replacement does not provide that direct definition at module level. '
                    'Review whole-function versus body scope, indentation, required signature and retained command/error branches. '
                    'If the original API is required, replace the region with the complete declaration at column zero and its '
                    'entire indented body, including required initialization and return paths; do not submit only a loop or body fragment. '
                    'An intentional API change needs human review. '
                    'No wrapper, dedent or other repair was applied; this advisory does not establish functional correctness.'})
        except (ValueError,SyntaxError,TypeError,RecursionError,UnicodeError) as exc:
            result['unavailable'].append({'filename':name,'reason':str(exc)})
    if result['unavailable']:
        result['status'] = 'incomplete'
    return result


def _unique_named_nodes(nodes, name):
    grouped = {}
    for node in nodes:
        grouped.setdefault(name(node), []).append(node)
    return {key: matches[0] for key, matches in grouped.items() if len(matches) == 1}


def _module_functions(tree):
    return _unique_named_nodes(
        (node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))),
        lambda function: function.name,
    )


def _return_scope_notes(filename, baseline, candidate):
    """Compare unique literal-True returns; no control-flow equivalence claim."""
    functions = (ast.FunctionDef, ast.AsyncFunctionDef)
    blocks = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With,
              ast.AsyncWith, ast.Match, ast.match_case, ast.ExceptHandler)
    def returns(function):
        found = []
        pending = [(node, ()) for node in function.body]
        while pending:
            node, context = pending.pop()
            if isinstance(node, (*functions, ast.ClassDef, ast.Lambda)):
                continue
            if isinstance(node, ast.Return) and isinstance(node.value, ast.Constant) and node.value.value is True:
                found.append((node.lineno, context))
            for field, value in ast.iter_fields(node):
                nested = context + ((type(node).__name__, field),) if isinstance(node, blocks) else context
                if isinstance(value, ast.AST):
                    pending.append((value, nested))
                elif isinstance(value, list):
                    pending.extend((child, nested) for child in value if isinstance(child, ast.AST))
        return found
    notes = []
    before, after = _module_functions(baseline), _module_functions(candidate)
    for name in sorted(before.keys() & after.keys()):
        old, new = returns(before[name]), returns(after[name])
        if len(old) != 1 or len(new) != 1:
            continue  # Multiple returns cannot be paired reliably by this heuristic.
        old_line, old_context = old[0]
        line, context = new[0]
        if len(context) < len(old_context) and old_context[:len(context)] == context:
            notes.append({'code': 'true_return_scope_widened', 'filename': filename,
                'name': name, 'line': line, 'baseline_line': old_line,
                'baseline_context': list(old_context), 'candidate_context': list(context),
                'message': 'The unique return True moved out of control-flow blocks compared with the saved baseline. '
                    'Review indentation, matching/missing-input behavior and fallback returns. '
                    'This may be an intentional refactor; no semantic equivalence or runtime failure is proved.'})
    return notes


def _argparse_notes(filename, tree):
    """Literal registrations only; never execute a parser or prove name resolution."""
    modules = {alias.asname or alias.name for node in tree.body if isinstance(node, ast.Import)
               for alias in node.names if alias.name == 'argparse'}
    constructors = {alias.asname or alias.name for node in tree.body
                    if isinstance(node, ast.ImportFrom) and node.module == 'argparse'
                    for alias in node.names if alias.name == 'ArgumentParser'}
    notes = []
    for function in ast.walk(tree):
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        nodes, pending = [], list(function.body)
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            nodes.append(node); pending.extend(ast.iter_child_nodes(node))
        assignments = [n for n in nodes if isinstance(n, ast.Assign) and len(n.targets) == 1
                       and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Call)]
        parsers = {n.targets[0].id for n in assignments
                   if (isinstance(n.value.func, ast.Name) and n.value.func.id in constructors)
                   or (isinstance(n.value.func, ast.Attribute) and n.value.func.attr == 'ArgumentParser'
                       and isinstance(n.value.func.value, ast.Name) and n.value.func.value.id in modules)}
        groups = {n.targets[0].id: n.value.func.value.id for n in assignments
                  if isinstance(n.value.func, ast.Attribute) and n.value.func.attr == 'add_subparsers'
                  and isinstance(n.value.func.value, ast.Name) and n.value.func.value.id in parsers}
        children = {n.targets[0].id: (groups[n.value.func.value.id], n.value.args[0].value) for n in assignments
                    if isinstance(n.value.func, ast.Attribute) and n.value.func.attr == 'add_parser'
                    and isinstance(n.value.func.value, ast.Name) and n.value.func.value.id in groups
                    and n.value.args and isinstance(n.value.args[0], ast.Constant)
                    and isinstance(n.value.args[0].value, str)}
        registrations = {}
        for node in nodes:
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == 'add_argument' and isinstance(node.func.value, ast.Name)
                    and node.func.value.id in parsers | set(children)
                    and not any(k.arg is None for k in node.keywords)):
                for argument in node.args:
                    if isinstance(argument, ast.Constant) and isinstance(argument.value, str) and argument.value.startswith('--'):
                        registrations.setdefault((node.func.value.id, argument.value), []).append(node.lineno)
        for (parser, option), lines in sorted(registrations.items()):
            if parser in children:
                root, command = children[parser]
                if (root, option) in registrations:
                    root_lines = sorted(registrations[(root, option)])
                    child_lines = sorted(lines)
                    notes.append({'code':'cli_option_on_root_and_subparser', 'filename':filename,
                        'line':min(lines), 'name':option, 'root_parser':root, 'subparser':command,
                        'root_registration_lines':root_lines, 'subparser_variable':parser,
                        'subparser_registration_lines':child_lines, 'function':function.name,
                        'message':f'{option} is registered on root parser {root} at lines {root_lines} '
                            f'and {command} subparser {parser} at lines {child_lines}. '
                            'Check whether the task permits global use; child defaults may also replace a root value. '
                            'This may be intentional. Literal AST observations do not prove parser binding or behavior.',
                        'correction_hint':f'If the owner requires {option} only on {command}, review removing '
                            f'the {root}.add_argument registration at lines {root_lines} while retaining '
                            f'{parser}.add_argument at lines {child_lines}. Preserve unrelated global options, '
                            'filter logic and other command branches. Use fresh source/region identities and '
                            'explicit authorization for any later edit; no automatic repair or retry is performed.'})
        namespaces = {n.targets[0].id for n in assignments
                      if isinstance(n.value.func, ast.Attribute) and n.value.func.attr == 'parse_args'
                      and isinstance(n.value.func.value, ast.Name) and n.value.func.value.id in parsers
                      and not any(k.arg in (None, 'namespace') for k in n.value.keywords)}
        known, dynamic = set(), False
        for node in nodes:
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            method = node.func.attr
            if method not in ('add_argument', 'add_subparsers', 'set_defaults'):
                continue
            if any(k.arg is None for k in node.keywords):
                dynamic = True; continue
            dest = next((k.value for k in node.keywords if k.arg == 'dest'), None)
            if dest is not None:
                if isinstance(dest, ast.Constant) and isinstance(dest.value, str):known.add(dest.value)
                else:dynamic = True
            elif method == 'add_argument':
                if not node.args or any(not isinstance(a, ast.Constant) or not isinstance(a.value, str) for a in node.args):
                    dynamic = True; continue
                flags = [a.value for a in node.args]
                selected = next((flag for flag in flags if flag.startswith('--')), flags[0])
                known.add(selected.lstrip('-').replace('-', '_'))
            if method == 'set_defaults':known.update(k.arg for k in node.keywords)
        if dynamic:
            continue  # Do not guess names created by dynamic argument definitions.
        seen = set()
        for node in sorted(nodes, key=lambda n: getattr(n, 'lineno', 0)):
            if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load)
                    and isinstance(node.value, ast.Name) and node.value.id in namespaces
                    and node.attr not in known and (node.value.id, node.attr) not in seen):
                seen.add((node.value.id, node.attr))
                notes.append({'code':'possible_unregistered_cli_attribute', 'filename':filename,
                    'line':node.lineno, 'name':node.attr,
                    'message':f'{node.value.id}.{node.attr} reads a parse_args result, but no literal argument/dest '
                        'registration was found in the same function. Review option spelling, boolean action '
                        'and the intended subparser. Helper/dynamic registration or rebinding may be valid; '
                        'this is not proof of missing registration or functional correctness.'})
    return notes


def _integer_arithmetic_notes(filename, baseline, candidate):
    """Flag added true division in an explicit exact-integer task."""
    def divisions(tree):
        return (node for node in ast.walk(tree)
                if isinstance(node, (ast.BinOp, ast.AugAssign)) and isinstance(node.op, ast.Div))

    remaining = Counter(ast.dump(node) for node in divisions(baseline))
    notes = []
    for node in sorted(divisions(candidate), key=lambda item: (item.lineno, item.col_offset)):
        shape = ast.dump(node)
        if remaining[shape]:
            remaining[shape] -= 1
            continue
        notes.append({
            'code': 'true_division_in_exact_integer_task',
            'filename': filename,
            'line': node.lineno,
            'message': f'Line {node.lineno} introduces true division in a task requiring exact integer '
                       'arithmetic. Python / can round integer operands before a later int() conversion. '
                       'Check whether this expression satisfies the requirement.',
        })
    return notes


def _mapping_lookup_notes(filename, baseline, candidate):
    """Compare literal keys on simple named receivers within paired assignments."""
    def assignments(function):
        return _unique_named_nodes(
            (node for node in function.body if isinstance(node, ast.Assign)
             and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)),
            lambda node: node.targets[0].id,
        )

    def lookups(expression):
        optional, indexed = set(), {}
        for node in ast.walk(expression):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == 'get' and node.args):
                receiver, key = node.func.value, node.args[0]
                if isinstance(receiver, ast.Name) and isinstance(key, ast.Constant) and type(key.value) is str:
                    optional.add((receiver.id, key.value))
            elif isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
                receiver, key = node.value, node.slice
                if isinstance(receiver, ast.Name) and isinstance(key, ast.Constant) and type(key.value) is str:
                    indexed.setdefault((receiver.id, key.value), node.lineno)
        return optional, indexed

    notes = []
    old_functions, new_functions = _module_functions(baseline), _module_functions(candidate)
    for function in sorted(old_functions.keys() & new_functions.keys()):
        before, after = assignments(old_functions[function]), assignments(new_functions[function])
        for target in sorted(before.keys() & after.keys()):
            old_optional, _ = lookups(before[target].value)
            new_optional, indexed = lookups(after[target].value)
            for receiver, key in sorted((old_optional - new_optional) & indexed.keys()):
                line = indexed[(receiver, key)]
                lookup = f'{receiver}[{key[:80]!r}]'
                notes.append({
                    'code': 'optional_mapping_lookup_removed', 'filename': filename,
                    'line': line, 'name': target, 'baseline_line': before[target].lineno,
                    'message': f'Line {line} reads {lookup} after the assignment lost its .get() lookup '
                               'for that key. Verify another guard handles records where the key is absent.',
                })
    return notes


def python_notes(report):
    result = {'scope': 'Retained final snapshots only; advisory heuristics, not correctness or policy verification',
              'notes': [], 'unavailable': [], 'implementation_correctness': 'not_verified',
              'python_validation': {'status':'unavailable', 'files':[],
                  'scope':'Hash-checked retained text; parsing and compilation without execution only. '
                      'Not source freshness, execution policy, sandbox verification or functional correctness.'}}
    files = report.get('final_files')
    hashes = report.get('candidate_hashes')
    request = report.get('request')
    scope = request.get('authorized_files') if isinstance(request, dict) else None
    if not all(isinstance(value, dict) for value in (files, hashes, scope)):
        result['unavailable'].append({'reason': 'Missing retained snapshots, hashes or file scope'})
        return result
    trees, retained = {}, {}
    description = request.get('description')
    exact_integer_task = (isinstance(description, str)
                          and 'exact integer arithmetic' in ' '.join(description.lower().split()))
    for name in scope:
        if not isinstance(name, str) or not name.endswith('.py'):
            continue
        text = files.get(name)
        row = {'filename':name, 'snapshot_integrity':'unavailable', 'ast_parsing':'not_performed',
               'compilation_without_execution':'not_performed', 'status':'unavailable'}
        result['python_validation']['files'].append(row)
        try:
            if not isinstance(text, str):
                raise ValueError('Missing text snapshot')
            data = text.encode('utf-8')
            if len(data) > MAX_BYTES:
                raise ValueError('Snapshot exceeds advisory size limit')
            if hashlib.sha256(data).hexdigest() != hashes.get(name):
                raise ValueError('Snapshot hash mismatch')
            row.update(snapshot_integrity='hash_matches', snapshot_sha256=hashes[name])
            retained[name] = text
            tree = ast.parse(text)
            row['ast_parsing'] = 'passed'
            if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
                raise ValueError('Snapshot exceeds advisory AST limit')
            trees[name] = tree
            try:
                _compile_tree(tree)
                row.update(compilation_without_execution='passed', status='passed_static_only')
            except SyntaxError as exc:
                row.update(compilation_without_execution='failed', status='failed',
                           error=_syntax_error(exc, text))
                result['notes'].append({'code':'python_compilation_failed','filename':name,'line':exc.lineno,
                    'message':'AST parsing passed, but compilation without execution failed: '+exc.msg+
                        '. No code ran; policy acceptance and functional correctness are not established.'})
            except Exception as exc:
                row.update(compilation_without_execution='unavailable', reason=type(exc).__name__+': '+str(exc)[:500])
                result['unavailable'].append({'filename':name,'reason':row['reason']})
        except (ValueError, SyntaxError, RecursionError, UnicodeError, MemoryError) as exc:
            if isinstance(exc, SyntaxError):
                row.update(ast_parsing='failed', status='failed', error=_syntax_error(exc, text))
                result['notes'].append({'code':'python_parsing_failed','filename':name,'line':exc.lineno,
                    'message':exc.msg+'. Inspect this location and preceding lines; no repair was inferred.',
                    'source_context':row['error']['source_context']})
            row['reason'] = type(exc).__name__+': '+str(exc)[:500]
            result['unavailable'].append({'filename': name, 'reason': str(exc)})
    checks = result['python_validation']['files']
    result['python_validation']['status'] = ('not_selected' if not checks else
        'failed' if any(r['status']=='failed' for r in checks) else
        'unavailable' if any(r['status']=='unavailable' for r in checks) else 'passed_static_only')
    result['region_shape_review'] = _region_shape_review(report, retained)
    result['notes'].extend(result['region_shape_review']['notes'])
    for name, tree in trees.items():
        result['notes'].extend(_argparse_notes(name, tree))
    functions = (ast.FunctionDef, ast.AsyncFunctionDef)
    # Compare saved baseline declarations, never infer authority from a report.
    # A missing direct declaration may be intentional (aliases/re-exports/dynamic
    # bindings); this is an advisory scope-loss warning, not Python resolution.
    baseline_files = report.get('inspected_files')
    result['public_api_review'] = {'basis': 'Saved baseline text; not authenticated or current source',
        'status': 'unavailable' if not isinstance(baseline_files, dict) else 'compared_available_files',
        'files': [], 'unavailable': []}
    api = result['public_api_review']
    if isinstance(baseline_files, dict):
        for name, tree in trees.items():
            try:
                baseline = baseline_files.get(name)
                if not isinstance(baseline, str) or len(baseline.encode()) > MAX_BYTES:
                    raise ValueError('Missing or oversized saved baseline text')
                before = ast.parse(baseline)
                if sum(1 for _ in ast.walk(before)) > MAX_NODES:
                    raise ValueError('Baseline exceeds advisory AST limit')
                required = sorted({node.name for node in before.body
                    if isinstance(node, functions) and not node.name.startswith('_')})
                direct = {node.name for node in tree.body if isinstance(node, functions)}
                api['files'].append({'filename': name, 'baseline_sha256': hashlib.sha256(baseline.encode()).hexdigest(),
                    'baseline_public_functions': required})
                result['notes'].extend(_return_scope_notes(name, before, tree))
                operations = scope[name]
                if isinstance(operations, list) and 'modify' in operations and baseline != retained[name]:
                    result['notes'].extend(_mapping_lookup_notes(name, before, tree))
                    if exact_integer_task:
                        result['notes'].extend(_integer_arithmetic_notes(name, before, tree))
                for missing in sorted(set(required) - direct):
                    locations = sorted(node.lineno for node in ast.walk(tree)
                        if isinstance(node, functions) and node.name == missing)
                    result['notes'].append({'code': 'missing_top_level_public_function', 'filename': name,
                        'name': missing, 'non_top_level_definition_lines': locations,
                        'message': 'Saved baseline defined this public function directly in the module. '
                            'Candidate has no direct module definition; check deletion or accidental indentation. '
                            'Nested/conditional definitions and aliases are not proven equivalent.'})
            except (ValueError, SyntaxError, RecursionError, UnicodeError) as exc:
                api['unavailable'].append({'filename': name, 'reason': str(exc)})
        if api['unavailable']:
            api['status'] = 'incomplete'
    exports = {}
    for name, tree in trees.items():
        for node in tree.body:
            if isinstance(node, functions):
                exports.setdefault(node.name, set()).add(name)
    for name, tree in trees.items():
        # This deliberately broad binding set suppresses warnings for local
        # parameters/assignments too. It is not Python name-resolution analysis.
        bound = set(dir(builtins))
        wildcard = False
        nodes = list(ast.walk(tree))
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bound.add(node.name)
            elif isinstance(node, ast.arg):
                bound.add(node.arg)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                bound.add(node.id)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    wildcard |= alias.name == '*'
                    bound.add(alias.asname or (alias.name.split('.')[0] if isinstance(node, ast.Import) else alias.name))
        def visit(node, ancestors=()):
            if isinstance(node, functions):
                if node.name in ancestors:
                    result['notes'].append({'code': 'nested_same_name_function', 'filename': name,
                        'line': node.lineno, 'name': node.name,
                        'message': 'Function is nested inside a same-named function; check indentation and outer return behavior.'})
                ancestors = ancestors + (node.name,)
            if ancestors and isinstance(node, ast.If) and isinstance(node.test, ast.Compare):
                test = node.test
                if len(test.ops) == len(test.comparators) == 1 and isinstance(test.ops[0], ast.Eq):
                    pairs = ((test.left, test.comparators[0]), (test.comparators[0], test.left))
                    if any(isinstance(left, ast.Name) and left.id == '__name__'
                           and isinstance(right, ast.Constant) and right.value == '__main__'
                           for left, right in pairs):
                        result['notes'].append({'code':'nested_module_entry_guard','filename':name,
                            'line':node.lineno,'name':ancestors[-1],
                            'message':'A literal module-entry guard is inside this function. Review indentation '
                                'and selected-region boundaries; the module entry point normally belongs outside '
                                'the function. This may be intentional and does not prove reachability or a '
                                'runtime failure. No code was moved or repaired.'})
            for child in ast.iter_child_nodes(node):
                visit(child, ancestors)
        try:
            visit(tree)
        except RecursionError:
            result['unavailable'].append({'filename': name, 'reason': 'Advisory traversal depth exceeded'})
        if not wildcard:
            seen = set()
            for node in nodes:
                if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
                    continue
                called = node.func.id
                origins = exports.get(called, set()) - {name}
                if called not in bound and origins and called not in seen:
                    seen.add(called)
                    result['notes'].append({'code': 'possible_missing_project_import', 'filename': name,
                        'line': node.lineno, 'name': called, 'defined_in': sorted(origins),
                        'message': 'Direct call has no apparent binding in this file; check imports or intentional dynamic bindings.'})
    return result
