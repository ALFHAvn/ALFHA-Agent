def clip_windows(intervals, start, end):
    """Keep windows that fit entirely within the report bounds."""
    return [[left, right] for left, right in intervals if start <= left and right <= end]
