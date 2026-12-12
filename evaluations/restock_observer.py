"""Trusted identity observations; no candidate loading, invocation or grading.

These functions are tested on hand-built objects and copied into the Docker
program outside the candidate namespace. They never receive expected answers.
"""


def input_containers(args):
    """Keep live references, including nested metadata, before candidate mutation."""
    pending = [(args, 0)]
    retained, seen = [], set()
    budget = 4096
    while pending:
        value, depth = pending.pop()
        budget -= 1
        if budget < 0 or depth > 16:
            raise ValueError('Input identity observation exceeds structural limits')
        kind = type(value)
        if kind in (list, dict):
            identity = id(value)
            if identity in seen:
                continue
            seen.add(identity)
            retained.append(value)
            if len(value) > 4096:
                raise ValueError('Input identity observation exceeds container limit')
            children = value.values() if kind is dict else value
            pending.extend((child, depth + 1) for child in children)
        elif kind not in (str, int, float, bool, type(None)):
            raise ValueError('Non-JSON input identity observation')
    return retained


def observe_restock(value, retained):
    """Return shape/identity evidence, not a grade or corrected candidate value."""
    fresh = False
    if (type(value) is dict and set(value) == {'shortages', 'total_units', 'cost_cents'}
            and type(value['shortages']) is list and len(value['shortages']) <= 4096):
        records = value['shortages']
        if all(type(row) is dict and set(row) == {'sku', 'units'} for row in records):
            outputs = [value, records, *records]
            input_ids = {id(container) for container in retained}
            output_ids = [id(container) for container in outputs]
            fresh = (len(set(output_ids)) == len(output_ids)
                     and all(identity not in input_ids for identity in output_ids))
    return {'result': value, 'fresh': fresh}
