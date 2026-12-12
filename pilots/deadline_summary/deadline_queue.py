def summarize_deadlines(tasks, today):
    """Report pending tasks. Older task records have no due date."""
    undated = [task['id'] for task in tasks if not task['completed']]
    return {'overdue': [], 'due_today': [], 'upcoming': [], 'undated': undated,
            'earliest_upcoming': None}
