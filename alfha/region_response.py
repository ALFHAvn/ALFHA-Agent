"""Pure bounded region-response validation; never imports or executes candidate code."""
import json

from git_checkpoints import SafetyError
from proposal_protocol import strict_json, MAX_RESPONSE_BYTES
from alfha.review_generation import completion_problem, response_metrics

CHECKLIST_FIELDS = ('required_operations', 'expected_behavior', 'edge_cases', 'forbidden_changes', 'verification_checks')


def implementation_checklist_schema():
    text={'type':'string','minLength':1,'maxLength':300}
    return {'type':'object','additionalProperties':False,'required':['signature',*CHECKLIST_FIELDS],
        'properties':{'signature':dict(text),**{name:{'type':'array','minItems':1,'maxItems':8,'items':dict(text)} for name in CHECKLIST_FIELDS}}}


def _validate_checklist(value):
    if type(value) is not dict or set(value)!={'signature',*CHECKLIST_FIELDS}:
        raise ValueError('Require signature and the five checklist arrays only')
    def text(item):
        return type(item) is str and bool(item.strip()) and len(item.encode('utf-8'))<=300
    if not text(value['signature']):raise ValueError('Checklist signature must be nonempty text, at most 300 bytes')
    for name in CHECKLIST_FIELDS:
        rows=value[name]
        if type(rows) is not list or not 1<=len(rows)<=8 or not all(text(row) for row in rows):
            raise ValueError('Checklist '+name+' requires 1-8 nonempty strings, each at most 300 bytes')


class RegionResponseError(SafetyError):
    def __init__(self, domain, message, raw=None):
        super().__init__(message)
        self.domain, self.raw = domain, raw


def validate_region_response(response, *, model, generation_profile, implementation_checklist=False):
    raw = None
    def fail(domain, message):
        raise RegionResponseError(domain, message, raw)
    if type(implementation_checklist) is not bool:
        fail('proposal_validation','Require explicit boolean implementation-checklist mode')
    try:
        if type(response) is not dict:
            fail('response_schema', 'Require a response dictionary')
        encoded = json.dumps(response, ensure_ascii=False, allow_nan=False)
        if len(encoded.encode()) > MAX_RESPONSE_BYTES * 4:
            fail('response_schema', 'Response exceeds retention limit')
        raw = json.loads(encoded)
    except (ValueError, UnicodeError, TypeError, RecursionError) as exc:
        fail('response_schema', 'Invalid response serialization: ' + str(exc)[:300])
    message = raw.get('message')
    if type(message) is not dict or message.get('role') != 'assistant' or raw.get('model') != model:
        fail('response_schema', 'Unverifiable model or assistant message')
    if message.get('tool_calls') not in (None, []):
        fail('unsupported_tool_calls', 'Native tool calls forbidden')
    if raw.get('done') is not True or raw.get('done_reason') != 'stop':
        problem = completion_problem(raw, generation_profile)
        fail('completion_verification', problem or 'Require explicit done=true and done_reason=stop')
    problem = completion_problem(raw, generation_profile)
    if problem:
        fail('completion_verification', problem)
    text = message.get('content')
    if (not isinstance(text, str) or not text.strip() or len(text.encode()) > MAX_RESPONSE_BYTES
            or message.get('thinking') is not None and not isinstance(message['thinking'], str)):
        fail('response_schema', 'Require bounded nonempty content and valid thinking metadata')
    try:
        document = strict_json(text)
        fields={'version','changes','implementation_checklist'} if implementation_checklist else {'version','changes'}
        if (type(document) is not dict or set(document) != fields
                or type(document['version']) is not int or document['version'] != 3):
            fail('proposal_validation', 'Require one complete v3 proposal object')
    except SafetyError as exc:
        fail('proposal_validation', str(exc))
    if implementation_checklist:
        try:_validate_checklist(document['implementation_checklist'])
        except (ValueError,UnicodeError) as exc:fail('proposal_validation',str(exc))
        return {'raw_response':raw,'text':json.dumps({'version':document['version'],'changes':document['changes']},ensure_ascii=True),
            'metrics':response_metrics(raw),'implementation_checklist':document['implementation_checklist']}
    return {'raw_response': raw, 'text': text, 'metrics': response_metrics(raw)}
