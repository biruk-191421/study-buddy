from flask import render_template


def render(context=None, **kwargs): 
    """Render the original 'progress.html'. Kept for backward compatibility."""
    ctx = {} if context is None else dict(context)
    ctx.update(kwargs)
    return render_template('progress.html', **ctx)


def get_progress_context(user_id=None, user_data=None, user_stats=None):
    """Return a simple dict of progress-related data suitable for UI consumption.

    This function is intended to be used by Reflex or other Python UIs that
    prefer to receive data (not HTML). If `user_stats` is provided it is used
    directly; otherwise, `user_data` and `user_id` may be used to compute stats.
    """
    if user_stats is None:
        # Lazy import to avoid circular imports in some setups
        try:
            from simple_app import get_user_stats
        except Exception:
            get_user_stats = None

        if user_id and user_data and get_user_stats:
            try:
                user_stats = get_user_stats(user_id)
            except Exception:
                user_stats = {}
        else:
            user_stats = {}

    return {
        'user_stats': user_stats,
    }
