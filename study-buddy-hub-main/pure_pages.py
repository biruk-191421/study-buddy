from py_templates import calendar_tpl, progress_tpl, goals_tpl


def calendar_page(current_user=None, user_data=None):
    """Return the calendar page rendered via the py_templates calendar_tpl."""
    return calendar_tpl.render(None, current_user=current_user, user_data=user_data)


def progress_page(current_user=None, user_data=None):
    """Return the progress page rendered via the py_templates progress_tpl."""
    return progress_tpl.render(None, current_user=current_user, user_data=user_data)


def goals_page(current_user=None, user_data=None):
    """Return the goals page rendered via the py_templates goals_tpl."""
    return goals_tpl.render(None, current_user=current_user, user_data=user_data)
