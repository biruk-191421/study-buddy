"""Beginner-friendly app logic: plain Python functions and data structures.

This module is intended for educational use and for calling from a Reflex
frontend. It intentionally uses simple functions, lists and dicts so beginners
can follow along.
"""
from typing import Dict, List, Optional
import hashlib

# In-memory storage (simple dicts/lists for demo)
USERS: Dict[str, Dict] = {}
USER_DATA: Dict[str, Dict] = {}


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def create_user(username: str, email: str, password: str) -> str:
    """Create a user and initialize user data. Returns user_id."""
    # very simple id scheme: length+1
    user_id = str(len(USERS) + 1)
    USERS[user_id] = {
        'id': user_id,
        'username': username,
        'email': email,
        'password_hash': hash_password(password),
    }
    USER_DATA[user_id] = {
        'goals': [],
        'tasks': [],
        'pomodoro_sessions': [],
        'xp': 0,
        'badges': [],
        'total_study_time': 0,
        'study_streak': 0,
        'completed_tasks': 0,
        'completed_goals': 0,
    }
    return user_id


def check_login(email: str, password: str) -> Optional[str]:
    """Return user_id if credentials match, otherwise None."""
    for uid, user in USERS.items():
        if user['email'] == email and user['password_hash'] == hash_password(password):
            return uid
    return None


def add_goal(user_id: str, title: str, description: str = "") -> Dict:
    goal = {'id': len(USER_DATA[user_id]['goals']) + 1, 'title': title, 'description': description, 'status': 'In Progress'}
    USER_DATA[user_id]['goals'].append(goal)
    return goal


def get_user_stats(user_id: str) -> Dict:
    data = USER_DATA[user_id]
    total_tasks = len(data['tasks'])
    completed_tasks = sum(1 for t in data['tasks'] if t.get('completed'))
    productivity = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    return {
        'xp': data['xp'],
        'badges': data['badges'],
        'total_study_time': data['total_study_time'],
        'study_streak': data['study_streak'],
        'completed_tasks': data['completed_tasks'],
        'completed_goals': data['completed_goals'],
        'productivity': round(productivity, 1),
        'total_tasks': total_tasks,
    }


def add_task(user_id: str, title: str, duration: int = 25) -> Dict:
    task = {'id': len(USER_DATA[user_id]['tasks']) + 1, 'title': title, 'duration': duration, 'completed': False}
    USER_DATA[user_id]['tasks'].append(task)
    return task


def complete_task(user_id: str, task_id: int) -> bool:
    for t in USER_DATA[user_id]['tasks']:
        if t['id'] == task_id and not t['completed']:
            t['completed'] = True
            USER_DATA[user_id]['xp'] += 10
            USER_DATA[user_id]['completed_tasks'] += 1
            return True
    return False
