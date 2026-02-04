from flask import render_template


def render(context=None, **kwargs):
    ctx = {} if context is None else dict(context)
    ctx.update(kwargs)
    return render_template('gamification.html', **ctx)


def get_gamification_context(user_id=None, user_data=None, user_stats=None):
    """Return gamification-related data as a plain dict for UI consumption."""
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

    badges = []
    xp = 0
    if user_stats:
        badges = user_stats.get('badges', [])
        xp = user_stats.get('xp', 0)

    return {
        'badges': badges,
        'xp': xp,
        'user_stats': user_stats,
    }
