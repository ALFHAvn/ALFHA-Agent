def summarize_usage(summary, start, end):
    """Return covered and idle time within the report bounds."""
    covered = summary['total_duration']
    return {'covered_ticks': covered, 'idle_ticks': end - start - covered}
