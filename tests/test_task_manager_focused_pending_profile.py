"""Pinned candidate strings and synthetic observations only; never execute candidate code."""
import ast
import base64
import copy
import hashlib
import io
import inspect
import json
import sys
import unittest
from unittest.mock import patch

from evaluations import task_manager_focused_pending_profile as profile
from evaluations import task_manager_pending_profile as reference
from tests.test_task_manager_profile import reviewed_files, verification
from tests.test_docker_transport import FakeDocker

# Exact preserved model output as non-executed regression data, including blank lines.
FOCUSED_MAIN = '''"""Small local CLI; completion is wired to the explicitly unfinished storage API."""
import argparse
from pathlib import Path

from storage import add_task, complete_task, load_tasks


def main(argv=None):

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', type=Path, default=Path('tasks.json'))

    commands = parser.add_subparsers(dest='command', required=True)

    list_parser = commands.add_parser('list')
    list_parser.add_argument('--pending', action='store_true', default=False)

    add = commands.add_parser('add')
    add.add_argument('title')

    complete = commands.add_parser('complete')
    complete.add_argument('task_id')

    args = parser.parse_args(argv)

    try:
        if args.command == 'add':
            print('Added: ' + add_task(args.file, args.title)['id'])

        elif args.command == 'list':
            if args.pending:
                pending_tasks = [task for task in load_tasks(args.file) if not task['completed']]
                for task in pending_tasks:
                    marker = ' '
                    print(f"[{marker}] {task['id']} {task['title']}")
            else:
                for task in load_tasks(args.file):
                    marker = 'x' if task['completed'] else ' '
                    print(f"[{marker}] {task['id']} {task['title']}")

        elif complete_task(args.file, args.task_id):
            print('Completed: ' + args.task_id)

        else:
            print('Task not found: ' + args.task_id)
            return 1

        return 0

    except (OSError, ValueError, NotImplementedError) as exc:
        print(str(exc))
        return 2




if __name__ == '__main__':
    raise SystemExit(main())
'''


def focused_files():
    return {'main.py': FOCUSED_MAIN, 'storage.py': reviewed_files()['storage.py']}


def frame(job):
    """Synthetic expected observations, not actual program results."""
    case = next(c for c in profile.cases() if c['id'] == job['request']['case_id'])
    initial = case['initial_storage_utf8']
    data = ((None if initial is None else initial.encode()) if case['require_unchanged_bytes']
            else json.dumps(case['expected_final_json']).encode())
    return {'version': 1, 'profile': profile.PROFILE, 'request_id': job['request']['request_id'],
            'case_id': case['id'], 'source_hashes': dict(profile.HASHES),
            'observations': [{'return_code': c['expected_return_code'], 'stdout': c['expected_stdout'],
                'stderr': c['expected_stderr'], 'error': None, 'exists': data is not None,
                'data_b64': None if data is None else base64.b64encode(data).decode('ascii')} for c in case['calls']],
            'entries': [] if data is None else ['tasks.json']}


def raw(job):
    doc = FakeDocker().doc
    return {'status': 'completed', 'exit_status': 0, 'timed_out': False, 'output_truncated': False,
            'io_incomplete': False, 'stderr': '', 'stdout': json.dumps(frame(job)),
            'policy_verification': [], 'identity': verification()['identity'], 'inspection': doc,
            'container_state': doc['State'],
            'cleanup': {'status': 'removed', 'verified_absent': True, 'evidence': {'mock_absent': True}}}


class FocusedPendingTests(unittest.TestCase):
    def setUp(self):
        self.reference_hash = reference.profile_hash()
        self.files = focused_files()
        self.assertEqual({k: hashlib.sha256(v.encode()).hexdigest() for k, v in self.files.items()}, dict(profile.HASHES))
        self.job = profile.build_job(self.files, 'mixed_pending')
        self.v = verification()

    def tearDown(self):
        self.assertEqual(reference.profile_hash(), self.reference_hash)
        self.assertEqual(reference.HASHES['main.py'], profile.REFERENCE_MAIN_SHA256)

    def grade(self, document=None, job=None, before=None, after=None):
        job = self.job if job is None else job
        return profile.grade(job, raw(self.job) if document is None else document,
                             self.v if before is None else before, self.v if after is None else after)

    def mutate_frame(self, change, job=None):
        job = self.job if job is None else job
        value = frame(job); change(value)
        document = raw(job); document['stdout'] = json.dumps(value)
        return self.grade(document, job=job)

    def test_eight_fixed_jobs_nine_calls_validate_and_synthetic_grade(self):
        self.assertEqual(profile.cases(), reference.cases())
        self.assertEqual(len(profile.cases()), 8)
        self.assertEqual(sum(len(c['calls']) for c in profile.cases()), 9)
        for case in profile.cases():
            job = profile.build_job(self.files, case['id'])
            self.assertEqual(profile.validate_job(job), case)
            self.assertTrue(self.grade(raw(job), job=job)['passed'])
            ast.parse(job['program'])  # Parse only; never exec the wrapper or candidate.
        self.assertIsNot(profile.fixed_cli_inputs(), profile.fixed_cli_inputs())

    def test_exact_worker_delta_and_no_hidden_answers_or_worker_import(self):
        original = reference.worker_text()
        expected = original.replace(profile.REFERENCE_MAIN_SHA256, profile.HASHES['main.py'], 1).replace(reference.PROFILE, profile.PROFILE, 1)
        self.assertEqual(profile.worker_text(), expected)
        self.assertEqual(profile.WORKER.read_bytes(), reference.WORKER.read_bytes())
        self.assertNotIn('expected_stdout', self.job['program'])
        self.assertNotIn('expected_final_json', self.job['program'])
        self.assertNotIn('Expecting property name enclosed', self.job['program'])
        self.assertNotIn('evaluations.task_manager_cli_worker', sys.modules)

    def test_missing_changed_or_extra_source_scope_is_rejected(self):
        for name in self.files:
            bad = dict(self.files); bad[name] += '\n'
            with self.assertRaises(ValueError): profile.build_job(bad, 'mixed_pending')
            bad = dict(self.files); bad.pop(name)
            with self.assertRaises(ValueError): profile.build_job(bad, 'mixed_pending')
        for name in ('../main.py', '/tmp/main.py', 'test_storage.py', 'README.md', 'docker.sock', 'Main.py'):
            with self.assertRaises(ValueError): profile.build_job({**self.files, name: 'unreviewed'}, 'mixed_pending')
        with self.assertRaises(TypeError): profile.HASHES['main.py'] = '0'*64
        with self.assertRaises(TypeError): profile.build_job(self.files, 'mixed_pending', hashes={})

    def test_incomplete_or_forged_job_binding_fails_closed(self):
        for field in self.job:
            bad = copy.deepcopy(self.job); bad.pop(field)
            self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')
        for field, value in (('profile_sha256', '0'*64), ('base_worker_sha256', '0'*64), ('program_sha256', '0'*64),
                             ('image', 'python:latest'), ('execution_authorized', True), ('program', self.job['program']+'\n')):
            bad = copy.deepcopy(self.job); bad[field] = value
            self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')
        for field, value in (('profile', reference.PROFILE), ('source_hashes', {}), ('sources', {}),
                             ('commands', [['list']]), ('fixture_b64', None), ('request_id', 'bad'), ('case_id', 'unknown')):
            bad = copy.deepcopy(self.job); bad['request'][field] = value
            self.assertEqual(self.grade(job=bad)['failure_domain'], 'job_policy')
        with self.assertRaises(ValueError): profile.build_job(self.files, 'unknown')

    def test_reference_profile_cannot_accept_focused_sources_or_jobs(self):
        with self.assertRaises(ValueError): reference.build_job(self.files, 'mixed_pending')
        with self.assertRaises(ValueError): reference.validate_job(self.job)
        self.assertNotEqual(profile.profile_hash(), self.reference_hash)

    def test_worker_and_case_drift_rejected_without_repins(self):
        for path in (profile.WORKER, profile.CASE_FILE):
            with patch.object(type(path), 'open', return_value=io.BytesIO(path.read_bytes()+b' ')):
                with self.assertRaises(ValueError):
                    profile.worker_text() if path == profile.WORKER else profile.cases()
        for text in ('no reviewed literals', reference.worker_text()+profile.REFERENCE_MAIN_SHA256):
            with patch.object(reference, 'worker_text', return_value=text):
                with self.assertRaises(ValueError): profile.worker_text()
        inputs = profile.fixed_cli_inputs(); inputs['mixed_pending']['commands'] = [['list']]
        with patch.object(profile, 'fixed_cli_inputs', return_value=inputs):
            with self.assertRaises(ValueError): profile.cases()
        with patch.object(reference, 'PROFILE', 'changed'):
            with self.assertRaises(ValueError): profile.build_job(self.files, 'mixed_pending')

    def test_grading_rules_match_frozen_reference_without_patching_globals(self):
        trees = [ast.parse(inspect.getsource(module.grade)) for module in (reference, profile)]
        for tree in trees:
            tree.body[0].body.pop(0)  # Different docstrings; all grading statements must remain identical.
        self.assertEqual(ast.dump(trees[0]), ast.dump(trees[1]))

    def test_native_entrypoint_always_denies_and_no_side_effects(self):
        with patch('subprocess.Popen', side_effect=AssertionError('No native process')), patch('socket.socket', side_effect=AssertionError('No native network')):
            self.assertFalse(profile.execute(self.job, authorized=True)['candidate_executed'])
            self.assertFalse(profile.execute()['execution_authorized'])
            profile.validate_job(self.job)

    def test_forged_success_missing_results_and_wrong_source_identity_rejected(self):
        for change in (lambda f: f.update(passed=True), lambda f: f.update(observations=[]),
                       lambda f: f.update(profile=reference.PROFILE), lambda f: f.update(source_hashes={}),
                       lambda f: f.update(request_id='0'*32), lambda f: f.update(version=True)):
            self.assertEqual(self.mutate_frame(change)['failure_domain'], 'result_protocol')
        for text in ('{', raw(self.job)['stdout']+'\n{}', '{"version":1,"version":1}', 'NaN'):
            document = raw(self.job); document['stdout'] = text
            self.assertEqual(self.grade(document)['failure_domain'], 'result_protocol')

    def test_wrong_output_storage_and_scratch_entries_fail_assertions(self):
        for key, value in (('stdout', 'forged success'), ('return_code', 1), ('stderr', 'noise')):
            self.assertEqual(self.mutate_frame(lambda f: f['observations'][0].update({key: value}))['status'], 'failed_assertion')
        changed = base64.b64encode(json.dumps(json.loads(profile.cases()[0]['initial_storage_utf8'])).encode()).decode()
        self.assertEqual(self.mutate_frame(lambda f: f['observations'][0].update(data_b64=changed))['status'], 'failed_assertion')
        self.assertEqual(self.mutate_frame(lambda f: f.update(entries=['tasks.json','left.tmp']))['status'], 'failed_assertion')

    def test_both_completion_observations_and_absent_storage_checked(self):
        job = profile.build_job(self.files, 'complete_then_pending')
        for index in (0, 1):
            self.assertEqual(self.mutate_frame(lambda f: f['observations'][index].update(data_b64=job['request']['fixture_b64']), job)['status'], 'failed_assertion')
        job = profile.build_job(self.files, 'absent_storage')
        self.assertEqual(self.mutate_frame(lambda f: f['observations'][0].update(exists=True, data_b64='W10='), job)['status'], 'failed_assertion')

    def test_policy_mismatch_missing_probes_identity_or_cleanup_rejected(self):
        missing = copy.deepcopy(self.v); missing['security_checks'].pop(next(iter(missing['security_checks'])))
        for before in ({}, missing):
            self.assertEqual(self.grade(before=before)['failure_domain'], 'runtime_verification')
        changed = copy.deepcopy(self.v); changed['identity']['daemon_id'] = 'changed'
        self.assertEqual(self.grade(after=changed)['failure_domain'], 'runtime_verification')
        for section, key, value in (('HostConfig','NetworkMode','bridge'), ('HostConfig','Privileged',True), ('Config','User','0:0')):
            document = raw(self.job); document['inspection'][section][key] = value
            self.assertEqual(self.grade(document)['failure_domain'], 'runtime_verification')
        for key, value in (('timed_out',True), ('output_truncated',True), ('io_incomplete',True), ('cleanup',{}), ('inspection',{}), ('exit_status',1)):
            document = raw(self.job); document[key] = value
            self.assertEqual(self.grade(document)['failure_domain'], 'runtime_verification')

    def test_runtime_errors_and_output_limits_are_not_functional_success(self):
        result = self.mutate_frame(lambda f: f['observations'][0].update(error='PermissionError', return_code=None))
        self.assertEqual(result['status'], 'runtime_error')
        self.assertEqual(result['failure_domain'], 'runtime')
        for key, value in (('stdout','x'*8193), ('data_b64',base64.b64encode(b'x'*16385).decode())):
            self.assertEqual(self.mutate_frame(lambda f: f['observations'][0].update({key:value}))['failure_domain'], 'result_protocol')
        self.assertEqual(self.mutate_frame(lambda f: f['observations'][0].update(return_code=True))['failure_domain'], 'result_protocol')

    def test_validation_and_grading_do_not_mutate_inputs(self):
        before = copy.deepcopy(self.job); document = raw(self.job); original = copy.deepcopy(document)
        self.grade(document)
        self.assertEqual(self.job, before); self.assertEqual(document, original)
        cases = profile.cases(); cases[0]['calls'][0]['expected_stdout'] = 'changed'
        self.assertNotEqual(profile.cases()[0]['calls'][0]['expected_stdout'], 'changed')
        files = dict(self.files); job = profile.build_job(files, 'mixed_pending'); files['main.py'] = 'changed'
        self.assertEqual(job['request']['sources']['main.py'], FOCUSED_MAIN)
