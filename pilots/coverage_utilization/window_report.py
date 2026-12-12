from coverage_windows import summarize_coverage
from window_clip import clip_windows
from window_metrics import summarize_usage


def usage_report(intervals, start, end):
    """Build a coverage report for the requested half-open time range."""
    clipped = clip_windows(intervals, start, end)
    summary = summarize_coverage(clipped)
    return {'windows': summary['windows'], 'metrics': summarize_usage(summary, start, end)}
