"""Mocked binding and grading only; never invoke candidate or worker code."""
import ast
import base64
import copy
import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
from evaluations import task_manager_complete_profile as profile
from tests.test_task_manager_rename_profile import files as rename_files
from tests.test_task_manager_profile import verification
from tests.test_docker_transport import FakeDocker


def files():
    values = rename_files()  # Data-only trusted text factory.
    old = "            task['completed'] = True\n            save_tasks(path, tasks)\n            return True"
    assert values['storage.py'].count(old) == 1
    values['storage.py'] = values['storage.py'].replace(old, "            if task['completed']:\n                return True\n" + old)
    return values


def frame(job):
    case = profile.validate_job(job); req = job['request']
    result = {'version': 1, **{k: req[k] for k in ('profile', 'request_id', 'case_id', 'source_hashes')}}
    if case['kind'] == 'cli':
        data = (None if case['initial_storage_utf8'] is None else case['initial_storage_utf8'].encode()) if case['require_unchanged_bytes'] else profile.storage_profile._encoded(case['expected_final_json'])
        result.update(entries=['tasks.json'] if data is not None else [], observations=[{
            'return_code': c['expected_return_code'], 'stdout': c['expected_stdout'],
            'stderr': c['expected_stderr'], 'error': None, 'exists': data is not None,
            'data_b64': None if data is None else base64.b64encode(data).decode()} for c in case['calls']])
    else:
        saved = copy.deepcopy(case['initial_json'])
        next(t for t in saved if t['id'] == case['task_id'])['completed'] = True
        result.update(entries=['tasks.json'], observation={
            'returned': case['expected_return'], 'exception_type': case['expected_exception_type'],
            'exception_message': case['expected_exception_message'],
            'same_failure': case['expected_exception_type'] is not None,
            'save_calls': [{'target_matches': True, 'tasks': saved}] * case['expected_save_calls'],
            'exists': True, 'data_b64': req['fixture_b64']})
    return result


def raw(job):
    doc = FakeDocker().doc
    return {'status': 'completed', 'exit_status': 0, 'timed_out': False, 'output_truncated': False,
            'io_incomplete': False, 'stderr': '', 'stdout': json.dumps(frame(job)),
            'identity': verification()['identity'], 'inspection': doc, 'container_state': doc['State'],
            'policy_verification': [], 'cleanup': {'status': 'removed', 'verified_absent': True, 'evidence': {'mock': True}}}


class CompleteProfileTests(unittest.TestCase):
    def setUp(self):
        self.files = files(); self.job = profile.build_job(self.files, 'pending_preserves_all_fields')
        self.v = verification()

    def grade(self, body=None, job=None, document=None, after=None):
        job = self.job if job is None else job
        doc = raw(job) if document is None else document
        if body is not None: doc['stdout'] = json.dumps(body)
        return profile.grade(job, doc, self.v, self.v if after is None else after)

    def test_all_nine_synthetic_cases_and_disabled_execution(self):
        rows = profile.cases(); self.assertEqual(len(rows), 9)
        self.assertEqual(sum(len(c['calls']) for c in rows if c['kind'] == 'cli'), 8)
        self.assertFalse(profile.EXECUTION_ENABLED)
        for case in rows:
            job = profile.build_job(self.files, case['id'])
            self.assertTrue(self.grade(job=job)['passed'], case['id'])
            self.assertFalse(job['execution_authorized'])
        with patch('subprocess.Popen', side_effect=AssertionError('No execution')):
            self.assertEqual(profile.execute(self.job, authorized=True)['status'], 'blocked')
        for module in ('task_manager_complete_fault_worker', 'task_manager_cli_worker'):
            self.assertNotIn('evaluations.' + module, sys.modules)

    def test_hash_scope_and_old_profile_rejection(self):
        for name in self.files:
            values = dict(self.files); values[name] += '\n'
            with self.assertRaises(ValueError): profile.build_job(values, 'missing_id')
        for name in ('../storage.py', 'README.md', 'docker.sock'):
            with self.assertRaises(ValueError): profile.build_job({**self.files, name: ''}, 'missing_id')
        for values in ({}, {'storage.py': self.files['storage.py']}, {**self.files, 'main.py': b'bytes'}):
            with self.assertRaises(ValueError): profile.build_job(values, 'missing_id')
        with self.assertRaises(ValueError): profile.build_job(self.files, 'unknown')
        with self.assertRaises(ValueError): profile.prior_profile.validate_files(self.files)

    def test_manifest_dependencies_and_worker_guards(self):
        with patch.object(profile, 'CASE_HASH', '0'*64), self.assertRaises(ValueError): profile.cases()
        for name in profile.DEPENDENCIES:
            with patch.object(profile, 'DEPENDENCIES', {name: '0'*64}), self.assertRaises(ValueError): profile.worker_text('cli')
        original = profile.CLI_WORKER.read_bytes()
        for value in (original.replace(b'reviewed-task-manager-cli-v1', b'other'), original + b'\n# reviewed-task-manager-cli-v1'):
            with patch.object(Path, 'read_bytes', return_value=value), patch.object(profile, '_binding', return_value={}):
                with self.assertRaisesRegex(ValueError, 'literal'): profile.worker_text('cli')
        with self.assertRaises(ValueError): profile.worker_text('other')

    def test_incomplete_rewritten_and_unauthorized_jobs(self):
        for key, value in [('version', True), ('request_id', 'bad'), ('case_id', 'unknown'), ('commands', [['rename','t1','evil']]), ('fixture_b64', None), ('source_hashes', {})]:
            job = copy.deepcopy(self.job); job['request'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError): profile.validate_job(job)
        for key, value in [('image', 'python:latest'), ('execution_authorized', True), ('profile_sha256', '0'*64), ('program', 'changed'), ('program_sha256', '0'*64)]:
            with self.subTest(key=key), self.assertRaises(ValueError): profile.validate_job({**self.job, key: value})
        for key in self.job:
            with self.assertRaises(ValueError): profile.validate_job({k:v for k,v in self.job.items() if k != key})
        with self.assertRaises(ValueError): profile.validate_job({**self.job, 'approved': True})

    def test_worker_text_is_fixed_bounded_and_compiles_without_execution(self):
        for case in profile.cases():
            text = profile.build_job(self.files, case['id'])['program']
            ast.parse(text); compile(text, '<never-executed-worker>', 'exec')
            self.assertLess(len(text.encode()), 100000)
            for secret in ('expected_final_json', 'expected_save_calls', 'expected_exception_type', str(Path.cwd())): self.assertNotIn(secret, text)
            self.assertIn('Restricted Linux container required', text)
            self.assertIn('check_event(event,args,root,os.path.realpath)', text)
        text = profile.build_job(self.files, 'completed_must_not_save')['program']
        for required in ("namespace['complete_task'](target,command[1])", "namespace['save_tasks']=original", 'same=exc is failure', 'raise failure'): self.assertIn(required, text)

    def test_program_identity_stable_across_hash_seeds(self):
        for name in ('pending_preserves_all_fields', 'pending_save_failure', 'completed_must_not_save'):
            request = profile.build_job(self.files, name)['request']; request['request_id'] = '0'*32
            script = ('import json,hashlib; from evaluations import task_manager_complete_profile as p; '
                      'r=json.loads(' + repr(json.dumps(request)) + '); '
                      'print(hashlib.sha256(p._program(r).encode()).hexdigest())')
            outputs = [subprocess.check_output([sys.executable, '-B', '-c', script], text=True, timeout=20,
                cwd=Path(__file__).resolve().parent.parent, env={**os.environ, 'PYTHONHASHSEED': seed}).strip() for seed in ('1', '23')]
            self.assertEqual(outputs[0], outputs[1])
            self.assertEqual(outputs[0], hashlib.sha256(profile._program(request).encode()).hexdigest())

    def test_cli_return_outputs_missing_persistence_and_field_changes(self):
        for key, value in [('return_code', 1), ('return_code', False), ('stdout', 'wrong'), ('stderr', 'wrong'), ('data_b64', self.job['request']['fixture_b64'])]:
            body = frame(self.job); body['observations'][0][key] = value
            self.assertFalse(self.grade(body)['passed'])
        for kind in ('metadata', 'order', 'title', 'id', 'extra_task'):
            body = frame(self.job); row = body['observations'][0]
            data = json.loads(base64.b64decode(row['data_b64']))
            if kind == 'metadata': data[1]['metadata']['priority'] = 9
            if kind == 'order': data.reverse()
            if kind == 'title': data[1]['title'] = 'changed'
            if kind == 'id': data[1]['id'] = 'changed'
            if kind == 'extra_task': data.append(copy.deepcopy(data[0]))
            row['data_b64'] = base64.b64encode(json.dumps(data).encode()).decode()
            with self.subTest(kind=kind): self.assertFalse(self.grade(body)['passed'])

    def test_noop_bytes_missing_file_and_second_call(self):
        job = profile.build_job(self.files, 'already_completed_preserves_bytes'); body = frame(job)
        state = json.loads(base64.b64decode(body['observations'][0]['data_b64']))
        body['observations'][0]['data_b64'] = base64.b64encode(profile.storage_profile._encoded(state)).decode()
        self.assertFalse(self.grade(body, job)['passed'])
        job = profile.build_job(self.files, 'missing_file'); body = frame(job)
        body['observations'][0].update(exists=True, data_b64=base64.b64encode(b'[]').decode()); body['entries'] = ['tasks.json']
        self.assertFalse(self.grade(body, job)['passed'])
        job = profile.build_job(self.files, 'repeated_complete'); body = frame(job)
        body['observations'][1]['return_code'] = 1
        result = self.grade(body, job); self.assertFalse(result['passed']); self.assertTrue(result['calls'][0]['passed'])

    def test_pending_requires_original_error_one_exact_save_and_unchanged_disk(self):
        job = profile.build_job(self.files, 'pending_save_failure')
        for kind in ('swallowed', 'returned', 'wrong_type', 'wrong_message', 'no_save', 'twice', 'path', 'payload', 'bytes', 'identity'):
            body = frame(job); row = body['observation']
            if kind == 'swallowed': row.update(exception_type=None, exception_message=None, same_failure=False)
            if kind == 'returned': row['returned'] = True
            if kind == 'wrong_type': row['exception_type'] = 'ValueError'
            if kind == 'wrong_message': row['exception_message'] = 'different'
            if kind == 'no_save': row['save_calls'] = []
            if kind == 'twice': row['save_calls'] *= 2
            if kind == 'path': row['save_calls'][0]['target_matches'] = False
            if kind == 'payload': row['save_calls'][0]['tasks'][1]['completed'] = False
            if kind == 'bytes': row['data_b64'] = base64.b64encode(b'[]').decode()
            if kind == 'identity': row['same_failure'] = False
            with self.subTest(kind=kind): self.assertFalse(self.grade(body, job)['passed'])

    def test_completed_requires_exact_true_no_exception_and_zero_saves(self):
        job = profile.build_job(self.files, 'completed_must_not_save')
        for kind in ('false', 'int', 'null', 'save', 'exception', 'identity', 'bytes'):
            body = frame(job); row = body['observation']
            if kind == 'false': row['returned'] = False
            if kind == 'int': row['returned'] = 1
            if kind == 'null': row['returned'] = None
            if kind == 'save': row['save_calls'] = [{'target_matches': True, 'tasks': []}]
            if kind == 'exception': row.update(exception_type='OSError', exception_message='controlled save failure', same_failure=True)
            if kind == 'identity': row['same_failure'] = True
            if kind == 'bytes': row['data_b64'] = base64.b64encode(b'[]').decode()
            with self.subTest(kind=kind): self.assertFalse(self.grade(body, job)['passed'])

    def test_forged_malformed_missing_or_extra_observations(self):
        for kind in ('header', 'missing', 'extra', 'forged', 'base64', 'identity', 'inventory', 'row_extra'):
            body = frame(self.job)
            if kind == 'header': body['request_id'] = 'f'*32
            if kind == 'missing': body['observations'] = []
            if kind == 'extra': body['observations'] *= 2
            if kind == 'forged': body['passed'] = True
            if kind == 'base64': body['observations'][0]['data_b64'] = '***'
            if kind == 'identity': body['version'] = True
            if kind == 'inventory': body['entries'] = 'tasks.json'
            if kind == 'row_extra': body['observations'][0]['passed'] = True
            with self.subTest(kind=kind): self.assertFalse(self.grade(body)['passed'])
        for text in ('bad', '{"version":1,"version":1}', '{}\nextra', 'x'*65537):
            value = raw(self.job); value['stdout'] = text
            self.assertFalse(self.grade(document=value)['passed'])
        job = profile.build_job(self.files, 'completed_must_not_save'); body = frame(job)
        body['observation']['same_failure'] = 0; self.assertFalse(self.grade(body, job)['passed'])

    def test_api_schema_and_runtime_classification(self):
        for name in ('pending_save_failure', 'completed_must_not_save'):
            job = profile.build_job(self.files, name)
            for key, value in [('same_failure', 1), ('save_calls', None), ('exists', 1),
                               ('exception_type', 12), ('exception_message', []), ('returned', 'True')]:
                body = frame(job); body['observation'][key] = value
                result = self.grade(body, job)
                self.assertFalse(result['passed']); self.assertEqual(result['failure_domain'], 'result_protocol')
            for key in frame(job)['observation']:
                body = frame(job); del body['observation'][key]
                self.assertFalse(self.grade(body, job)['passed'])
            body = frame(job); body['observation']['passed'] = True
            self.assertFalse(self.grade(body, job)['passed'])
            body = frame(job); body['entries'].append('leftover.tmp')
            self.assertFalse(self.grade(body, job)['passed'])
            body = frame(job); body['observation'].update(exception_type='ValueError', exception_message='unexpected')
            result = self.grade(body, job)
            self.assertEqual(result['status'], 'runtime_error'); self.assertEqual(result['failure_domain'], 'runtime')

    def test_runtime_verification_policy_and_cleanup_fail_closed(self):
        for key, value in [('timed_out', True), ('exit_status', 1), ('stderr', 'unexpected'), ('output_truncated', True), ('io_incomplete', True), ('inspection', {}), ('container_state', {}), ('identity', {}), ('policy_verification', ['bad']), ('cleanup', {'verified_absent': True, 'status': 'removed'})]:
            doc = raw(self.job); doc[key] = value
            with self.subTest(key=key):
                result = self.grade(document=doc); self.assertFalse(result['passed'])
                self.assertEqual(result['failure_domain'], 'runtime_verification')
        after = copy.deepcopy(self.v); after['identity']['image_id'] = 'changed'
        self.assertFalse(self.grade(after=after)['passed'])


if __name__ == '__main__': unittest.main()
