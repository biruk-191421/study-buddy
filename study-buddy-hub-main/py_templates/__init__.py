"""py_templates package: convenience imports for template wrappers."""
from . import index_tpl as index
from . import landing_tpl as landing
from . import login_tpl as login
from . import signup_tpl as signup
from . import notfound_tpl as notfound
from . import leaderboard_tpl as leaderboard
from . import groups_tpl as groups
from . import goals_tpl as goals
from . import gamification_tpl as gamification
from . import calendar_tpl as calendar
from . import base_tpl as base
from . import progress_tpl as progress
from . import profile_tpl as profile
from . import pomodoro_tpl as pomodoro

__all__ = [
    'index','landing','login','signup','notfound','leaderboard',
    'groups','goals','gamification','calendar','base','progress','profile','pomodoro'
]
