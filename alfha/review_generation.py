"""Explicit review generation profiles and evidence-only latency accounting."""
import json
import math

from git_checkpoints import SafetyError

TIMEOUT_SECONDS = 180
PROFILES = ('standard', 'bounded-direct', 'bounded-thinking')


def settings(profile='standard'):
    if not isinstance(profile, str) or profile not in PROFILES:
        raise SafetyError('Generation profile must be standard, bounded-direct or bounded-thinking')
    result = {'options': {'temperature': 0, 'num_ctx': 8192}}
    if profile in ('bounded-direct', 'bounded-thinking'):
        result['think'] = profile == 'bounded-thinking'
        result['options']['num_predict'] = 4096
    return result


def request_metrics(payload):
    """Byte/character counts, never an estimated tokenizer count."""
    messages = payload.get('messages') or []
    return {'serialized_request_bytes': len(json.dumps(payload, ensure_ascii=True).encode()),
            'schema_bytes': len(json.dumps(payload.get('format'), ensure_ascii=True).encode()),
            'message_characters': sum(len(m.get('content', '')) for m in messages),
            'thinking_requested': payload.get('think'),
            'output_token_limit': payload.get('options', {}).get('num_predict'),
            'tokenizer_count': None}


def response_metrics(raw):
    def number(key):
        value = raw.get(key)
        return value if type(value) in (int, float) and math.isfinite(value) and value >= 0 else None
    result = {key: number(key) for key in ('prompt_eval_count', 'eval_count')}
    for key in ('total_duration', 'load_duration', 'prompt_eval_duration', 'eval_duration'):
        value = number(key)
        result[key + '_seconds'] = None if value is None else value / 1_000_000_000
    message = raw.get('message') or {}
    result['thinking_characters'] = len(message.get('thinking') or '')
    result['proposal_characters'] = len(message.get('content') or '')
    result['done'] = raw.get('done')
    result['done_reason'] = raw.get('done_reason')
    seconds = result['eval_duration_seconds']
    result['generated_tokens_per_second'] = result['eval_count'] / seconds if seconds and result['eval_count'] is not None else None
    result['thinking_tokens'] = None  # API counter includes generation; no per-field tokenizer evidence.
    return result


def completion_problem(raw, profile):
    settings(profile)
    if raw.get('done_reason') == 'length':
        return 'Generation token limit reached; proposal is incomplete and cannot be staged'
    if raw.get('done') is False:
        return 'Generation completion is false; proposal cannot be staged'
    if profile in ('bounded-direct', 'bounded-thinking'):
        if raw.get('done') is not True or raw.get('done_reason') != 'stop':
            return 'Bounded generation requires done=true and done_reason=stop; completion evidence unavailable'
        count = raw.get('eval_count')
        if type(count) is not int or not 0 <= count <= 4096:
            return 'Bounded generation requires an eval_count within the requested 4096-token limit'
        if profile == 'bounded-direct' and (raw.get('message') or {}).get('thinking'):
            return 'Thinking content returned despite think=false; bounded profile was not honored'
    return None
