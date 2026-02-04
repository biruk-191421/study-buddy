from flask import render_template


def render(context=None, **kwargs):
    ctx = {} if context is None else dict(context)
    ctx.update(kwargs)
    return render_template('goals.html', **ctx)


def get_goals_context(user_id=None, user_data=None, user_stats=None):
    """Return goals-related data as a plain dict for UI consumption."""
    if user_stats is None:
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

    goals = []
    if user_data and user_id and user_id in user_data:
        goals = user_data[user_id].get('goals', [])

    return {
        'goals': goals,
        'user_stats': user_stats,
    }
