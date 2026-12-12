"""Validate explicitly selected review notes; no authority, source IO or execution."""
import hashlib

from git_checkpoints import SafetyError, _path
from selected_regions import _digest
from alfha.review_python import MAX_BYTES


def bind_findings(report, document):
    """Consistency binding only, never authentication or a correction request."""
    if (not isinstance(document,dict) or set(document)!={'version','report_sha256','findings'}
            or type(document['version']) is not int or document['version']!=1):
        raise ValueError('Require findings version 1 with report_sha256 and findings only')
    try:report_hash=_digest(report)
    except SafetyError as exc:raise ValueError('Report cannot be consistently hashed') from exc
    if document['report_sha256']!=report_hash:
        raise ValueError('Findings belong to a different saved report')
    rows=document['findings']
    if not isinstance(rows,list) or not 1<=len(rows)<=20:
        raise ValueError('Require 1–20 explicit findings')
    request=report.get('request')
    scope=request.get('authorized_files') if isinstance(request,dict) else None
    files,hashes=report.get('final_files'),report.get('candidate_hashes')
    if any(not isinstance(item,dict) for item in (scope,files,hashes)):
        raise ValueError('Missing scoped candidate snapshots')
    result=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'filename','line','problem','requested_change'}:
            raise ValueError('Each finding requires filename, line, problem and requested_change only')
        name=row['filename']
        try:_path(name)
        except (SafetyError,TypeError) as exc:raise ValueError('Invalid finding filename') from exc
        ops=scope.get(name)
        if not isinstance(ops,list) or 'read' not in ops or 'modify' not in ops:
            raise ValueError('Findings require recorded read/modify scope')
        text=files.get(name)
        if not isinstance(text,str) or len(text.encode())>MAX_BYTES:
            raise ValueError('Missing or oversized candidate snapshot')
        if hashlib.sha256(text.encode()).hexdigest()!=hashes.get(name):
            raise ValueError('Candidate hash mismatch')
        line=row['line']
        if type(line) is not int or not 1<=line<=len(text.split('\n')):
            raise ValueError('Finding line outside retained candidate')
        if any(not isinstance(row[key],str) or not row[key].strip() or len(row[key].encode())>2000
               for key in ('problem','requested_change')):
            raise ValueError('Require nonempty problem/change text, each at most 2000 bytes')
        result.append(dict(row))
    return {'status':'bound_saved_notes','report_sha256':report_hash,'findings':result,
        'origin':'Explicit caller input; author identity and semantic accuracy are not authenticated',
        'scope':'Notes only; no source freshness check, automatic repair or new generation request',
        'application_authorized':False,'execution_authorized':False,'generation_authorized':False}
