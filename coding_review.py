"""Scoped coding review command. Preview by default; no execution or source apply."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from coding_workflow import MODEL, validate_request
from git_checkpoints import SafetyError, _path, _reparse, _source_snapshot
from proposal_protocol import MAX_RESPONSE_BYTES, strict_json
from region_generation import LiveRegionReview
from region_request import REGION_MODELS, build_region_request
from region_review import open_region_review
from review_report import render_diff
from selected_regions import _digest


def _context():
    root = Path(__file__).resolve().parent
    if Path.cwd().resolve() != root:
        raise SafetyError('Planned review must run from the project root with python -m coding_review')
    return {'project_root': str(root), 'pid': os.getpid(),
            'review_temp_root': str(Path(tempfile.gettempdir()).resolve())}


def _read_plan(path, digest, task_path, request, selections, model, model_digest):
    if type(digest) is not str or not re.fullmatch('[0-9a-f]{64}', digest):
        detail = 'missing' if digest is None else (
            f'{len(digest)} characters' if type(digest) is str else 'non-string value')
        raise SafetyError('--plan-sha256 requires exactly 64 lowercase hexadecimal characters; received '
                          + detail + '. No staging or generation started.')
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES or hashlib.sha256(raw).hexdigest() != digest:
        raise SafetyError('Frozen plan size/hash mismatch')
    plan = strict_json(raw.decode('utf-8-sig'))
    with Path(task_path).open('rb') as stream:
        task_bytes = stream.read(MAX_RESPONSE_BYTES + 1)
    if len(task_bytes) > MAX_RESPONSE_BYTES:
        raise SafetyError('Task grew beyond the inspection limit')
    if (type(plan) is not dict or plan.get('request') != request
            or plan.get('selections') != selections or plan.get('model') != model
            or plan.get('command_module') != 'coding_review'
            or type(plan.get('operation_budget')) is not int or plan['operation_budget'] != 6
            or type(plan.get('maximum_requests')) is not int or plan['maximum_requests'] != 1
            or type(plan.get('retries')) is not int or plan['retries'] != 0
            or plan.get('authorization') != {'generation': False, 'candidate_execution': False, 'source_application': False}
            or any(value is not False for value in plan.get('authorization', {}).values())
            or plan.get('generation_profile') != 'bounded-direct'
            or plan.get('presentation') not in ('function-focused-v1', 'legacy')
            or type(plan.get('include_selected_source', False)) is not bool
            or type(plan.get('implementation_checklist', False)) is not bool
            or plan.get('command_source_sha256') != hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
            or plan.get('task_sha256') != hashlib.sha256(task_bytes).hexdigest()):
        raise SafetyError('Frozen task, command, model, limits or permissions mismatch')
    template = plan.get('template')
    if (type(template) is not dict or type(template.get('expected_model_digest')) is not str
            or not re.fullmatch('[0-9a-f]{64}', template['expected_model_digest'])
            or model_digest is not None and model_digest != template['expected_model_digest']):
        raise SafetyError('Frozen expected model digest mismatch')
    root = Path(__file__).resolve().parent
    name = _path(plan.get('acceptance_path'))
    acceptance = root / name
    if any(_reparse(p) for p in (acceptance, *acceptance.parents)):
        raise SafetyError('Acceptance manifest link/reparse point rejected')
    with acceptance.open('rb') as stream:
        acceptance_bytes = stream.read(MAX_RESPONSE_BYTES + 1)
    if (len(acceptance_bytes) > MAX_RESPONSE_BYTES
            or hashlib.sha256(acceptance_bytes).hexdigest() != plan.get('acceptance_sha256')):
        raise SafetyError('Frozen acceptance manifest changed')
    return plan


def _verify_plan(plan, job, context):
    if _context() != context:
        raise SafetyError('Project root or execution context changed; no confirmation')
    if job.template() != plan['template']:
        raise SafetyError('Fresh source/regions/request do not match frozen template')
    protected = plan.get('protected_source_snapshots', {})
    if type(protected) is not dict or len(protected) > 10:
        raise SafetyError('Invalid protected source inventory')
    for path, expected in protected.items():
        if _source_snapshot(Path(path)) != expected:
            raise SafetyError('Protected source state changed')


def _read_task(path):
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise SafetyError('Task file exceeds 65536 bytes; reduce its explicit scope')
    document = strict_json(raw.decode('utf-8-sig'))
    fields = {'request', 'selections'}
    if type(document) is not dict or set(document) not in (fields, fields | {'source_binding'}):
        raise SafetyError('Task file requires request and selections with optional source_binding')
    request = validate_request(document['request'])
    if 'tool_policy' in request:
        raise SafetyError('This region command does not use native tools or proposal recovery')
    binding = document.get('source_binding')
    if 'source_binding' in document:
        if type(binding) is not dict or set(binding) != {'starting_commit', 'file_hashes'}:
            raise SafetyError('Source binding requires a starting_commit and exact file_hashes')
        commit, hashes = binding['starting_commit'], binding['file_hashes']
        if (type(commit) is not str or not re.fullmatch('[0-9a-f]{40}(?:[0-9a-f]{24})?', commit)
                or type(hashes) is not dict or set(hashes) != set(request['authorized_files'])
                or any(type(digest) is not str or not re.fullmatch('[0-9a-f]{64}', digest)
                       for digest in hashes.values())):
            raise SafetyError('Invalid source binding commit or scoped file hashes')
    return request, document['selections'], binding


def read_task(path):
    request, selections, _ = _read_task(path)
    return request, selections


def run(path, *, model=MODEL, generate=False, model_digest=None, plan_path=None, plan_sha256=None,
        selected_source=False, input_fn=input, emit=print):
    """Saved tasks are data; live dispatch still needs the API's fresh confirmation."""
    if type(selected_source) is not bool:
        raise SafetyError('Require explicit boolean selected-source mode')
    if selected_source and plan_path is not None:
        raise SafetyError('Do not override frozen-plan presentation; use its verified selected-source setting')
    if type(generate) is not bool or model not in REGION_MODELS:
        raise SafetyError('Require explicit generation mode and a supported exact model tag')
    if generate:
        if type(model_digest) is not str or not re.fullmatch('[0-9a-f]{64}', model_digest):
            raise SafetyError('--generate requires an explicit --model-digest SHA256')
    elif model_digest is not None:
        raise SafetyError('--model-digest is only used with --generate; preview never contacts Ollama')
    request, selections, binding = _read_task(path)
    plan = None
    context = None
    if plan_path is not None:
        context = _context()
        plan = _read_plan(plan_path, plan_sha256, path, request, selections, model, model_digest)
    elif plan_sha256 is not None:
        raise SafetyError('--plan-sha256 requires --plan')
    presentation = plan['presentation'] if plan is not None else 'legacy' if selected_source else 'function-focused-v1'
    include_selected_source = plan.get('include_selected_source', False) if plan is not None else selected_source
    implementation_checklist = plan.get('implementation_checklist', False) if plan is not None else False
    handle = None
    try:
        handle = open_region_review(request, selections)
        if binding is not None:
            manifest = handle.report()['region_manifest']
            if (binding['starting_commit'] != manifest['source_snapshot']['head']
                    or binding['file_hashes'] != manifest['file_hashes']):
                raise SafetyError('Task source binding changed. Regenerate the task from function names.')
            emit('Task source binding verified against the current commit and scoped files.')
        def verify_current(stage):
            _verify_plan(plan, job, context)
            if _read_plan(plan_path, plan_sha256, path, request, selections, model, model_digest) != plan:
                raise SafetyError('Frozen plan changed during review')
            handle._report['plan_verification'] = {
                'plan_sha256': plan_sha256, 'template_sha256': _digest(plan['template']),
                'context': context, 'last_verified_stage': stage,
                'scope': 'Consistency only; not generation, execution or application authority'}
            handle._save()
        job = None
        if plan is not None:
            job = LiveRegionReview(handle, generation_profile='bounded-direct',
                expected_model_digest=plan['template']['expected_model_digest'],
                presentation=presentation, include_selected_source=include_selected_source, implementation_checklist=implementation_checklist, model=model)
            verify_current('opened')
            emit('Frozen plan verified in this process: ' + json.dumps(context, ensure_ascii=True))
        if not generate:
            prepared = build_region_request(handle, generation_profile='bounded-direct',
                presentation=presentation, include_selected_source=include_selected_source, implementation_checklist=implementation_checklist, model=model)
            emit('PREVIEW ONLY: no model request, candidate execution or source application.')
            emit(json.dumps({'regions': handle.preview(), 'prepared_request': prepared}, ensure_ascii=True, indent=2))
            return 0
        job = job or LiveRegionReview(handle, generation_profile='bounded-direct', expected_model_digest=model_digest,
                               presentation=presentation, include_selected_source=include_selected_source, implementation_checklist=implementation_checklist, model=model)
        confirmation_digest = job.preview()['prepared_request']['payload_sha256']
        def show_preview(message):
            emit(message)
            emit('Current payload SHA256 (copy the next line):')
            emit(confirmation_digest)
        def ask_confirmation(prompt):
            if plan is not None:
                verify_current('before_confirmation')
            answer = input_fn(prompt + '\n')
            if plan is not None:
                verify_current('after_confirmation')
            return answer
        result = job.prompt(input_fn=ask_confirmation, emit=show_preview)
        report = handle.report()
        python_validation = report.get('python_review_notes', {}).get('python_validation', {})
        emit(json.dumps({'status': result['status'], 'model': model, 'model_requests': result['model_requests'],
            'response_seconds': result.get('response_seconds'), 'authorization_expired': result['authorization_expired'],
            'static_review_ready': report['ready_for_human_review'], 'budget_used': report['budget_used'],
            'errors': list(dict.fromkeys(result['errors'] + report['errors'])),
            'generation_errors': result['errors'], 'staging_errors': report['errors'],
            'rejected_changes': report['rejected_changes'],
            'missing_required_changes': report['missing_required_changes'], 'validation': report['validation'],
            'python_validation_status': python_validation.get('status', 'unavailable'),
            'source_integrity': 'verified_by_staging' if result.get('source_unchanged') is True else 'not_established_see_errors',
            'staging_discarded': report['workspace_discarded'],
            'functional_correctness': 'not_tested', 'source_application': False}, ensure_ascii=True, indent=2))
        emit(render_diff(report))
        emit('Static review only; no candidate tests or functional execution performed.')
        return 0 if report['ready_for_human_review'] else 2
    finally:
        if handle is not None:
            if not handle.report()['consumed']:
                handle.cancel()
            emit('Preserved review report: ' + json.dumps(str(handle.report_path), ensure_ascii=True))


def main(argv=None, *, input_fn=input, emit=print):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', help='UTF-8 JSON containing request and explicit function selections')
    parser.add_argument('--model', choices=REGION_MODELS, default=MODEL)
    parser.add_argument('--selected-source', action='store_true',
                        help='Explicit selected-line scope instead of whole-function mode; cannot override a frozen plan')
    parser.add_argument('--generate', action='store_true', help='Offer one freshly confirmed local request; never execute/apply code')
    parser.add_argument('--model-digest', help='Expected installed-model SHA256; required only for generation')
    parser.add_argument('--plan', help='Optional frozen plan verified inline in the same process')
    parser.add_argument('--plan-sha256', help='Explicit SHA256 for --plan; never an authorization')
    args = parser.parse_args(argv)
    try:
        return run(args.task, model=args.model, generate=args.generate, model_digest=args.model_digest,
                   plan_path=args.plan, plan_sha256=args.plan_sha256,
                   selected_source=args.selected_source, input_fn=input_fn, emit=emit)
    except (SafetyError, ValueError, OSError, EOFError, KeyboardInterrupt) as exc:
        emit('Review stopped: ' + json.dumps(str(exc), ensure_ascii=True))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
