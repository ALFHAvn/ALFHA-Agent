"""Reopen a bounded local review report. No generation, staging, or apply API."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from alfha.review_acceptance import assessment
from alfha.review_python import python_notes
from git_checkpoints import MAX_FILE_BYTES

MAX_REPORT_BYTES = 2_000_000


def _model_checklist(report):
    generation=report.get('region_generation')
    value=generation.get('model_implementation_checklist') if isinstance(generation,dict) else None
    if not isinstance(value,dict):return None
    content=value.get('content')
    warnings=[]
    from alfha.region_response import _validate_checklist
    try:
        _validate_checklist(content)
    except (ValueError, UnicodeError):
        warnings.append('Saved checklist is incomplete or malformed; do not infer requirement coverage.')
    else:
        signature=content['signature'].strip()
        try:
            tree=ast.parse(signature+'\n    pass\n')
            if (len(tree.body)!=1 or type(tree.body[0]) is not ast.FunctionDef
                    or len(tree.body[0].body)!=1 or type(tree.body[0].body[0]) is not ast.Pass
                    or tree.body[0].decorator_list):
                raise ValueError('Not one function declaration')
        except (SyntaxError, ValueError, RecursionError):
            warnings.append('Checklist signature is not one valid Python function declaration; compare the required signature with the diff.')
        transport={'replace_region','replace_lines','edit_workspace_file','write_workspace_file'}
        if all(item.strip() in transport for item in content['required_operations']):
            warnings.append('Required operations list only edit commands, not the computations or state changes needed by the task.')
    return {'content':content,'origin':'Untrusted recorded model plan; not independent acceptance or execution evidence',
            'review_warnings':warnings,'requirement_coverage':'not_verified',
            'acceptance_authority':False,'execution_authorized':False,'source_application_authorized':False}


def review_context(report):
    """Display-only recorded requirements; never a source-access authorization."""
    request = report.get('request')
    if not isinstance(request, dict):
        return {'requirements_status': 'unavailable', 'task_description': None,
                'recorded_file_scope': None, 'required_changed_files': None}
    return {'requirements_status': 'saved_request_not_authenticated',
            'task_description': request.get('description') if isinstance(request.get('description'), str) else None,
            'recorded_file_scope': request.get('authorized_files') if isinstance(request.get('authorized_files'), dict) else None,
            'required_changed_files': request.get('required_changed_files') if isinstance(request.get('required_changed_files'), list) else None,
            'review_reminder': 'Compare implementation with every requested behavior, including exact output whitespace. Matching generated tests do not verify implementation.'}


def load_report(path):
    # Bound reads even if the file grows. Do not follow paths stored in a report.
    with Path(path).open('rb') as stream:
        data = stream.read(MAX_REPORT_BYTES + 1)
    if len(data) > MAX_REPORT_BYTES:
        raise ValueError('Review report exceeds the 2 MB inspection limit')
    report = json.loads(data)
    if not isinstance(report, dict) or report.get('schema_version') != 1:
        raise ValueError('Expected an interactive review report with schema_version=1')
    for key in ('status', 'run_id', 'combined_diff'):
        if not isinstance(report.get(key), str):
            raise ValueError('Missing or invalid report field: ' + key)
    return report


def render_report(report, expected_tests=None):
    # JSON escaping prevents candidate text from issuing terminal control codes.
    # Retained claims are displayed as claims, never as fresh verification.
    fields = ('run_id', 'status', 'model_requests', 'budget_used', 'budget',
              'ready_for_human_review', 'source_unchanged', 'workspace_discarded',
              'validation', 'errors', 'missing_required_changes', 'candidate_hashes',
              'combined_diff', 'final_files', 'generation_profile', 'failure_domain',
              'request_metrics', 'response_metrics', 'timeout_seconds', 'timeout_kind')
    selected = {key: report[key] for key in fields if key in report}
    # Recompute, ignoring any embedded acceptance/authorization or expected tests.
    selected['review_assessment'] = assessment(report, expected_tests)
    selected['review_context'] = review_context(report)
    selected['python_review_notes'] = python_notes(report)
    if _model_checklist(report) is not None:selected['model_implementation_checklist']=_model_checklist(report)
    rejected = report.get('rejected_changes')
    if isinstance(rejected, list):
        selected['rejected_operations'] = [{key: row[key] for key in
            ('sequence', 'status', 'charged_operations', 'error', 'diagnostic') if key in row}
            for row in rejected if isinstance(row, dict)]
    return ('Saved evidence only; claims have not been reverified. No generation, '
            'execution, source application, or authorization is restored.\n' +
            json.dumps(selected, ensure_ascii=True, indent=2))


def render_diff(report, expected_tests=None):
    """Readable saved diff; never interpret terminal controls or report paths."""
    diff = report.get('combined_diff')
    if not isinstance(diff, str):
        raise ValueError('Missing or invalid report field: combined_diff')
    # Split only actual LF. Escape CR, ESC, tabs, bidi and other nonprintable
    # characters, without converting literal backslash-n into line breaks.
    safe = '\n'.join(''.join(char if char.isprintable() else ascii(char)[1:-1]
                            for char in line) for line in diff.split('\n'))
    return ('Saved diff only; source state has not been reverified. No code ran; '
            'no application or execution permission is granted.\n'
            +('Model implementation checklist: '+json.dumps(_model_checklist(report),ensure_ascii=True)+'\n' if _model_checklist(report) is not None else '')+
            'Recorded requirements: ' + json.dumps(review_context(report), ensure_ascii=True) + '\n'
            'Assessment: ' + json.dumps(assessment(report, expected_tests), ensure_ascii=True) +
            '\nPython review notes: ' + json.dumps(python_notes(report), ensure_ascii=True) +
            '\n--- BEGIN SAVED DIFF ---\n' + (safe or '(No staged diff)') +
            '\n--- END SAVED DIFF ---')


def _brief(value, limit=300):
    """Escape untrusted terminal text and mark truncation explicitly."""
    text = json.dumps(value,ensure_ascii=True)
    return text if len(text) <= limit else text[:limit] + '... [truncated; inspect detailed view]'


def _render_summary(report, checked):
    requirements = checked['requirements_review']
    failed = (requirements['status']=='needs_revision' or
              checked['python_validation']['status']=='failed' or
              checked['test_preservation_status']=='failed_or_unavailable' or
              checked['test_contract_status']=='failed_selected_files')
    outcome = ('revision required' if failed else 'not ready' if checked['structural_readiness']=='not_ready'
               else 'evidence unavailable' if requirements['status']=='unavailable' or
                    checked['python_validation']['status']=='unavailable' or
                    checked['structural_readiness']=='unverified' else 'human review required')
    lines = ['Review: '+outcome,
        'Saved evidence only; source freshness and recorded cleanup claims are not reverified.',
        'Task: '+_brief(requirements['recorded_request'],600),
        'Structural readiness: '+checked['structural_readiness'],
        'Python parsing/compilation: '+checked['python_validation']['status']+' (no execution)',
        'Requirement review: '+requirements['status'],
        'Test contract: '+checked['test_contract_status']+'; preservation: '+checked['test_preservation_status'],
        'Recorded operation budget: '+_brief(report.get('budget_used'))+' / '+_brief(report.get('budget')),
        'Files (saved snapshots; scope is recorded, not new authorization):']
    request=report.get('request')
    scope=request.get('authorized_files',{}) if isinstance(request,dict) else {}
    scope=scope if isinstance(scope,dict) else {}
    files=report.get('final_files');files=files if isinstance(files,dict) else {}
    hashes=report.get('candidate_hashes');hashes=hashes if isinstance(hashes,dict) else {}
    baseline=report.get('inspected_files');baseline=baseline if isinstance(baseline,dict) else {}
    names=sorted(name for name in set(scope)|set(files) if isinstance(name,str))
    integrity_issue=not names
    if not names:lines.append('  Snapshot/scope evidence unavailable')
    for index,name in enumerate(names):
        text=files.get(name)
        if not isinstance(text,str) or len(text.encode())>MAX_FILE_BYTES:
            state='candidate unavailable/oversized'
            integrity_issue=True
        elif hashlib.sha256(text.encode()).hexdigest()!=hashes.get(name):
            state='candidate HASH MISMATCH'
            integrity_issue=True
        elif not isinstance(baseline.get(name),str):
            state='candidate hash matches; baseline unavailable'
        else:
            state=('changed' if baseline[name]!=text else 'unchanged')+'; candidate hash matches'
        if name not in scope:
            state+='; UNSCOPED snapshot'
            integrity_issue=True
        if index<20:
            lines.append('  '+_brief(name,160)+': '+state+'; recorded operations '+_brief(scope.get(name),120))
    if len(names)>20:lines.append('  '+str(len(names)-20)+' more files; inspect detailed view')
    if integrity_issue and not failed:lines[0]='Review: evidence unavailable'
    attached=checked['owner_findings']
    findings=attached.get('findings',[])
    if findings:
        lines.append('Selected requirement findings: '+str(len(findings))+
                     ' (caller notes, not independently verified; no approval granted)')
        for row in findings[:5]:
            lines.append('  '+_brief(row['filename'],120)+':'+str(row['line'])+
                         ': '+_brief(row['problem'],300))
            lines.append('    Requested change: '+_brief(row['requested_change'],300))
        if len(findings)>5:
            lines.append('  '+str(len(findings)-5)+' more selected findings; inspect --checklist')
    notices=[]
    model_plan=_model_checklist(report)
    if model_plan is not None:
        notices.extend('Model plan advisory: '+_brief(warning) for warning in model_plan['review_warnings'])
    for key in ('errors','missing_required_changes'):
        rows=report.get(key)
        if isinstance(rows,list):notices.extend(key+': '+_brief(row) for row in rows)
    rejected=report.get('rejected_changes')
    if isinstance(rejected,list):
        notices.extend('Rejected operation: '+_brief(row.get('error',row.get('status'))) for row in rejected if isinstance(row,dict))
    detail=requirements.get('selected_check_result',{})
    notices.extend('Requirement: '+_brief(row) for row in detail.get('diagnostics',[]))
    notices.extend('Python warning '+_brief(row.get('code'),80)+' in '+_brief(row.get('filename'),120)+
                   ': '+('expected_declaration='+_brief(row['expected_declaration'],160)+'; '
                        if 'expected_declaration' in row else '')+_brief(row.get('message'))+
                       ('; nearby_source='+_brief(row['source_context'],800) if row.get('source_context') else '')
                   for row in checked['python_warnings'])
    notices.extend('Python evidence unavailable: '+_brief(row) for row in checked['python_unavailable'])
    lines.append('Review notes:')
    lines.extend('  '+notice for notice in notices[:10])
    if not notices:lines.append('  No listed warnings; this does not establish correctness.')
    if len(notices)>10:lines.append('  '+str(len(notices)-10)+' more notes; inspect detailed JSON and --checklist')
    lines.extend(['Functional correctness: not verified by this inspection; no code was executed.',
                  'Human acceptance and execution/application authorization: not granted.',
                  'Inspect --diff before decisions; --checklist shows complete selected diagnostics.'])
    return '\n'.join(lines)


def render_summary(report, expected_tests=None, preservation=None, findings=None, *, task_manager_requirements=False, list_only_search=False):
    """Recomputed concise review; never trusts an embedded summary or source path."""
    from alfha.review_checklist import checklist
    checked=checklist(report,expected_tests,preservation,findings,task_manager_requirements=task_manager_requirements,list_only_search=list_only_search)
    return _render_summary(report,checked)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', help='Exact path to the saved interactive report.json')
    parser.add_argument('--diff', action='store_true',
                        help='Display the saved diff line by line with a fresh evidence assessment')
    parser.add_argument('--checklist', action='store_true',help='Concise offline review checklist; not task acceptance')
    parser.add_argument('--summary',action='store_true',help='Readable offline review brief; no correctness/approval grant')
    parser.add_argument('--task-manager-requirements',action='store_true',
                        help='Explicit advisory storage requirement review; checklist/summary only, never execution')
    parser.add_argument('--task-manager-search-scope',action='store_true',
                        help='Owner requires --search only on list in main.py; bounded conflict check, not functional verification')
    parser.add_argument('--preserve-unittest',nargs=2,action='append',default=[],metavar=('FILENAME','BASELINE_FILE'))
    parser.add_argument('--allow-test-import',nargs=3,action='append',default=[],metavar=('FILENAME','MODULE','NAME'))
    parser.add_argument('--findings',help='Explicit bounded findings JSON bound to this saved report; checklist/summary only')
    parser.add_argument('--test-contract', nargs=2, action='append', default=[],
                        metavar=('FILENAME', 'EXPECTED_FILE'),
                        help='Explicit owner-supplied expected test source; never executed')
    args = parser.parse_args(argv)
    try:
        if sum((args.checklist,args.diff,args.summary))>1:
            raise ValueError('Select one of checklist, diff or summary views')
        if (args.preserve_unittest or args.allow_test_import or args.findings or args.task_manager_requirements or args.task_manager_search_scope) and not (args.checklist or args.summary):
            raise ValueError('Selected review checks require --checklist or --summary')
        expected = {}
        for name, path in args.test_contract:
            if name in expected:
                raise ValueError('Duplicate expected contract filename: ' + name)
            with Path(path).open('rb') as stream:
                data = stream.read(MAX_FILE_BYTES + 1)
            if len(data) > MAX_FILE_BYTES:
                raise ValueError('Expected contract exceeds the text size limit')
            expected[name] = data.decode('utf-8')
        report = load_report(args.report)
        if args.checklist or args.summary:
            from alfha.review_checklist import checklist
            selected={}
            for name,path in args.preserve_unittest:
                if name in selected:raise ValueError('Duplicate preservation filename')
                with Path(path).open('rb') as stream:data=stream.read(256001)
                if len(data)>256000:raise ValueError('Preservation baseline exceeds size limit')
                selected[name]={'baseline_source':data.decode('utf-8'),'allowed_import_additions':[]}
            for name,module,symbol in args.allow_test_import:
                if name not in selected:raise ValueError('Import allowance requires selected baseline')
                selected[name]['allowed_import_additions'].append([module,symbol])
            findings=None
            if args.findings:
                from proposal_protocol import strict_json,MAX_RESPONSE_BYTES
                with Path(args.findings).open('rb') as stream:data=stream.read(MAX_RESPONSE_BYTES+1)
                if len(data)>MAX_RESPONSE_BYTES:raise ValueError('Findings exceed 65536-byte limit')
                from git_checkpoints import SafetyError
                try:findings=strict_json(data.decode('utf-8'))
                except SafetyError as exc:raise ValueError('Invalid findings JSON: '+str(exc)) from exc
            result=checklist(report,expected or None,selected or None,findings=findings,
                             task_manager_requirements=args.task_manager_requirements,list_only_search=args.task_manager_search_scope)
            print(_render_summary(report,result) if args.summary else json.dumps(result,ensure_ascii=True,indent=2))
            return 2 if (result['test_preservation_status']=='failed_or_unavailable' or
                         result['python_validation']['status'] in ('failed','unavailable') or
                         result['test_contract_status']=='failed_selected_files' or
                         result['requirements_review']['status'] in ('needs_revision','unavailable')) else 0
        result = assessment(report, expected or None)
        render = render_diff if args.diff else render_report
        print(render(report, expected or None))
        return 2 if result['test_contract_status'] == 'failed_selected_files' else 0
    except (OSError, ValueError, UnicodeError) as exc:
        print('Cannot inspect report: ' + ascii(str(exc)))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
