"""Offline metrics from preserved review/benchmark reports. No model calls."""
import argparse
import hashlib
import json
from pathlib import Path

from alfha.review_generation import request_metrics, response_metrics


def summarize(record, label):
    rows = record.get('attempts') or [record.get('review', record)]
    result = []
    for index, row in enumerate(rows):
        raw = row.get('raw_response')
        payload = row.get('payload') or {}
        result.append({'label': label, 'attempt': row.get('attempt_id', index),
            'response_seconds': row.get('response_seconds'), 'status': row.get('status'),
            'request': request_metrics(payload), 'response_available': bool(raw),
            'response': response_metrics(raw) if raw else None})
    return result


def load_summary(path):
    with Path(path).open('rb') as stream:
        data = stream.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError('Latency inspection input exceeds 2 MB')
    record = json.loads(data)
    if not isinstance(record, dict):
        raise ValueError('Expected a saved report object')
    return {'path': str(path), 'sha256': hashlib.sha256(data).hexdigest(),
            'rows': summarize(record, Path(path).name)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reports', nargs='+')
    args = parser.parse_args()
    print(json.dumps([load_summary(path) for path in args.reports], indent=2))
