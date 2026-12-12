"""Offline historical JSON replay only. Never verifies a live runtime or grants permits."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
from git_checkpoints import SafetyError

from . import task_manager_pending_profile as profile
from .execution_backend import ContainerPolicy, exact_json_equal
from .task_manager_profile import _strict

SCHEMA = 'pending-cli-historical-json-v1'
MAX_REPORT_BYTES = 32 * 1024 * 1024


def _identity(value):
    """Decode only the fixed policy's JSON form, after exact wire-schema comparison."""
    if type(value) is not dict or type(value.get('policy')) is not dict:
        raise ValueError('Missing historical identity/policy')
    expected = ContainerPolicy().plan(profile.PINNED_IMAGE)
    # This is an explicit wire schema, not a recursive tuple/list repair heuristic.
    wire = copy.deepcopy(expected)
    if type(wire['host_mounts']) is not tuple or wire['host_mounts'] != ():
        raise ValueError('Unsupported current host-mount policy; review codec version')
    wire['host_mounts'] = []
    if not exact_json_equal(value['policy'], wire):
        raise ValueError('Historical JSON policy differs from complete fixed wire schema')
    decoded = copy.deepcopy(value)
    decoded['policy']['host_mounts'] = ()
    return decoded


def _verification(value):
    if type(value) is not dict or type(value.get('current_verification')) is not dict:
        raise ValueError('Missing historical verification/current evidence')
    decoded = copy.deepcopy(value)
    for key in ('identity', 'identity_after'):
        decoded[key] = _identity(value.get(key))
    decoded['current_verification']['observed_identity'] = _identity(value['current_verification'].get('observed_identity'))
    return decoded


def replay_report(report):
    """Recompute fixed-case historical grades; reported pass/approval flags are ignored."""
    result = {'schema':SCHEMA, 'status':'replay_rejected', 'cases':[],
              'fresh_runtime_verification':False, 'evidence_authenticated':False,
              'execution_authorized':False, 'source_application_authorized':False,
              'model_requests':0, 'native_jobs':0,
              'scope':'Historical saved data only; not current source/runtime evidence or a permit',
              'policy_encoding':'Exact fixed JSON policy; only empty host_mounts array decodes to tuple'}
    try:
        fixed = profile.cases()
        if (type(report) is not dict or type(report.get('schema_version')) is not int or report['schema_version'] != 1
                or report.get('status') != 'completed' or report.get('profile_sha256') != profile.profile_hash()
                or type(report.get('reviewed_jobs')) is not list or len(report['reviewed_jobs']) != len(fixed)
                or type(report.get('cases')) is not list or len(report['cases']) != len(fixed)):
            raise ValueError('Require complete eight-job historical pending report and matching profile')
        for job, entry, case in zip(report['reviewed_jobs'], report['cases'], fixed):
            profile.validate_job(job)
            if (type(entry) is not dict or entry.get('case_id') != case['id']
                    or job['request']['case_id'] != case['id'] or type(entry.get('execution')) is not dict):
                raise ValueError('Historical case inventory/order or execution evidence missing')
            before = _verification(entry.get('isolation_before'))
            after = _verification(entry.get('isolation_after'))
            execution = copy.deepcopy(entry['execution'])
            execution['identity'] = _identity(execution.get('identity'))
            grade = profile.grade(job, execution, before, after)
            result['cases'].append({'case_id':case['id'], 'historical_grade':grade})
        passed = sum(row['historical_grade']['passed'] is True for row in result['cases'])
        result['passed_jobs'] = passed
        result['required_jobs'] = len(fixed)
        result['status'] = 'historical_regrade_passed' if passed == len(fixed) else 'historical_regrade_failed'
        result['note'] = 'No original evidence was edited; strict native validators remain unchanged'
    except (ValueError, TypeError, KeyError, OSError, RecursionError, UnicodeError) as exc:
        result['error'] = type(exc).__name__+': '+str(exc)[:500]
        result['status'] = 'replay_rejected'
        # No partial score if required evidence/schema is unavailable.
        result.pop('passed_jobs', None)
    return result


def load_report(path, expected_sha256):
    """Caller-selected path/hash only; bounded input, no embedded paths followed."""
    if type(expected_sha256) is not str or not re.fullmatch('[a-f0-9]{64}', expected_sha256):
        raise ValueError('Require explicit lowercase saved-report SHA-256')
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_REPORT_BYTES+1)
    if len(raw) > MAX_REPORT_BYTES or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('Saved report size/hash mismatch')
    return _strict(raw.decode('utf-8'))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report')
    parser.add_argument('--expected-sha256', required=True)
    args = parser.parse_args(argv)
    from resource_readiness import workload_guard, check_readiness
    try:
        with workload_guard('regression'):
            ready = check_readiness('regression')
            if not ready['ready']:
                print(json.dumps({'status':'resource_rejected','readiness':ready})); return 2
            result = replay_report(load_report(args.report, args.expected_sha256))
            result['source_report_sha256'] = args.expected_sha256
            print(json.dumps(result,indent=2,ensure_ascii=True))
            return 0 if result['status'] == 'historical_regrade_passed' else 2
    except (ValueError, OSError, UnicodeError, RecursionError, SafetyError) as exc:
        print(json.dumps({'status':'replay_rejected','error':str(exc)},ensure_ascii=True)); return 2


if __name__ == '__main__': raise SystemExit(main())
