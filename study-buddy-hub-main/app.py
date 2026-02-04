from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
import simple_app

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Expose some builtins to Jinja templates that templates expect (e.g. min/max)
app.jinja_env.globals.update(min=min, max=max)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Simple in-memory user storage
users = {}
user_data = {}  # Store user-specific data

class User(UserMixin):
    def __init__(self, id, username, email, password_hash):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash

@login_manager.user_loader
def load_user(user_id):
    if user_id in users:
        return users[user_id]
    return None

@app.route('/')
def index():
    if current_user.is_authenticated:
        user_stats = get_user_stats(current_user.id)
        uid = current_user.id
        udata = user_data.get(uid, {})
        tasks = udata.get('tasks', [])
        # Pass tasks inside user_stats for templates that expect it
        merged = dict(user_stats)
        merged['tasks'] = tasks
        return render_template('index.html', user_stats=merged)
    else:
        return render_template('landing.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = None
        for u in users.values():
            if u.email == email:
                user = u
                break
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required', 'error')
        elif password != confirm_password:
            flash('Passwords do not match', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
        elif any(u.email == email for u in users.values()):
            flash('Email already registered', 'error')
        elif any(u.username == username for u in users.values()):
            flash('Username already taken', 'error')
        else:
            # Create user
            user_id = str(len(users) + 1)
            password_hash = generate_password_hash(password)
            user = User(user_id, username, email, password_hash)
            users[user_id] = user
            
            # Initialize user data
            user_data[user_id] = {
                'goals': [],
                'tasks': [],
                'pomodoro_sessions': [],
                'xp': 0,
                'badges': [],
                'total_study_time': 0,  # in minutes
                'study_streak': 0,
                'completed_tasks': 0,
                'completed_goals': 0,
                'last_study_date': None
            }
            
            login_user(user)
            flash('Account created successfully!', 'success')
            return redirect(url_for('index'))
    
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/profile')
@login_required
def profile():
    user_stats = get_user_stats(current_user.id)
    return render_template('profile.html', user_stats=user_stats)

@app.route('/groups')
@login_required
def groups():
    user_stats = get_user_stats(current_user.id)
    return render_template('groups.html', user_stats=user_stats)

@app.route('/calendar')
@login_required
def calendar():
    uid = current_user.id
    stats = get_user_stats(uid)
    udata = user_data.get(uid, {})
    # include tasks and goals for the calendar template
    merged = dict(stats)
    merged['tasks'] = udata.get('tasks', [])
    merged['goals'] = udata.get('goals', [])
    return render_template('calendar.html', user_stats=merged, event=None)

@app.route('/progress')
@login_required
def progress():
    uid = current_user.id
    stats = get_user_stats(uid)
    return render_template('progress.html', user_stats=stats)

@app.route('/goals')
@login_required
def goals_page():
    uid = current_user.id
    stats = get_user_stats(uid)
    goals_list = user_data.get(uid, {}).get('goals', [])
    return render_template('goals.html', goals=goals_list, user_stats=stats)

@app.route('/pomodoro')
@login_required
def pomodoro():
    user_stats = get_user_stats(current_user.id)
    return render_template('pomodoro.html', user_stats=user_stats)

@app.route('/gamification')
@login_required
def gamification():
    user_stats = get_user_stats(current_user.id)
    return render_template('gamification.html', user_stats=user_stats)

@app.route('/leaderboard')
@login_required
def leaderboard():
    user_stats = get_user_stats(current_user.id)
    return render_template('leaderboard.html', user_stats=user_stats)

@app.route('/<path:path>')
def not_found(path):
    return render_template('notfound.html')


# Simple JSON API endpoints for UI clients (e.g. Reflex)
@app.route('/api/signup', methods=['POST'])
def api_signup():
    data = request.get_json() or request.form
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not email or not password:
        return jsonify({'success': False, 'error': 'Missing fields'}), 400
    user_id = simple_app.create_user(username, email, password)
    return jsonify({'success': True, 'user_id': user_id})


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json() or request.form
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({'success': False, 'error': 'Missing credentials'}), 400
    user_id = simple_app.check_login(email, password)
    if user_id:
        return jsonify({'success': True, 'user_id': user_id})
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401


@app.route('/api/stats/<user_id>', methods=['GET'])
def api_stats(user_id):
    try:
        stats = simple_app.get_user_stats(user_id)
    except Exception:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    return jsonify({'success': True, 'stats': stats})


@app.route('/api/add_goal', methods=['POST'])
def api_add_goal():
    data = request.get_json() or request.form
    user_id = data.get('user_id')
    title = data.get('title')
    description = data.get('description', '')
    if not user_id or not title:
        return jsonify({'success': False, 'error': 'Missing fields'}), 400
    goal = simple_app.add_goal(user_id, title, description)
    return jsonify({'success': True, 'goal': goal})


@app.route('/api/add_task', methods=['POST'])
def api_add_task():
    data = request.get_json() or request.form
    user_id = data.get('user_id')
    title = data.get('title')
    duration = int(data.get('duration', 25))
    if not user_id or not title:
        return jsonify({'success': False, 'error': 'Missing fields'}), 400
    task = simple_app.add_task(user_id, title, duration)
    return jsonify({'success': True, 'task': task})


@app.route('/api/complete_task', methods=['POST'])
def api_complete_task():
    data = request.get_json() or request.form
    user_id = data.get('user_id')
    task_id = int(data.get('task_id', 0))
    if not user_id or not task_id:
        return jsonify({'success': False, 'error': 'Missing fields'}), 400
    ok = simple_app.complete_task(user_id, task_id)
    return jsonify({'success': ok})

# API routes for functionality
@app.route('/api/add_goal', methods=['POST'])
@login_required
def add_goal():
    data = request.get_json()
    user_goals = user_data[current_user.id]['goals']
    goal = {
        'id': len(user_goals) + 1,
        'title': data.get('title'),
        'description': data.get('description'),
        'category': data.get('category'),
        'due_date': data.get('due_date'),
        'measurement': data.get('measurement'),
        'progress': 0,
        'status': 'In Progress'
    }
    user_goals.append(goal)
    return jsonify({'success': True, 'goal': goal})

@app.route('/api/add_task', methods=['POST'])
@login_required
def add_task():
    data = request.get_json()
    user_tasks = user_data[current_user.id]['tasks']
    task = {
        'id': len(user_tasks) + 1,
        'title': data.get('title'),
        'date': data.get('date'),
        'time': data.get('time'),
        'duration': data.get('duration'),
        'priority': data.get('priority'),
        'completed': False
    }
    user_tasks.append(task)
    return jsonify({'success': True, 'task': task})

@app.route('/api/complete_task/<int:task_id>', methods=['POST'])
@login_required
def complete_task(task_id):
    user_tasks = user_data[current_user.id]['tasks']
    for task in user_tasks:
        if task['id'] == task_id and not task['completed']:
            task['completed'] = True
            # Award XP for completing task
            user_data[current_user.id]['xp'] += 10
            user_data[current_user.id]['completed_tasks'] += 1
            # Check for badges
            check_badges(current_user.id)
            return jsonify({'success': True, 'xp_gained': 10})
    return jsonify({'success': False, 'error': 'Task not found or already completed'})

@app.route('/api/add_pomodoro_session', methods=['POST'])
@login_required
def add_pomodoro_session():
    data = request.get_json()
    user_sessions = user_data[current_user.id]['pomodoro_sessions']
    session = {
        'id': len(user_sessions) + 1,
        'note': data.get('note'),
        'duration': data.get('duration', 25),
        'completed_at': data.get('completed_at')
    }
    user_sessions.append(session)
    
    # Award XP for completing pomodoro session
    user_data[current_user.id]['xp'] += 5
    user_data[current_user.id]['total_study_time'] += session['duration']
    # Check for badges
    check_badges(current_user.id)
    
    return jsonify({'success': True, 'session': session, 'xp_gained': 5})

def check_badges(user_id):
    user_stats = user_data[user_id]
    badges = user_stats['badges']
    
    # First Pomodoro Badge
    if user_stats['pomodoro_sessions'] and len(user_stats['pomodoro_sessions']) >= 1 and 'first_pomodoro' not in [b['id'] for b in badges]:
        badges.append({
            'id': 'first_pomodoro',
            'name': 'Getting Started',
            'description': 'Completed your first Pomodoro session',
            'icon': '⏰',
            'rarity': 'common'
        })
    
    # Task Master Badge
    if user_stats['completed_tasks'] >= 5 and 'task_master' not in [b['id'] for b in badges]:
        badges.append({
            'id': 'task_master',
            'name': 'Task Master',
            'description': 'Completed 5 tasks',
            'icon': '✅',
            'rarity': 'common'
        })
    
    # Study Warrior Badge
    if user_stats['total_study_time'] >= 120 and 'study_warrior' not in [b['id'] for b in badges]:  # 2 hours
        badges.append({
            'id': 'study_warrior',
            'name': 'Study Warrior',
            'description': 'Studied for 2 hours total',
            'icon': '⚔️',
            'rarity': 'uncommon'
        })
    
    # Goal Crusher Badge
    if user_stats['completed_goals'] >= 1 and 'goal_crusher' not in [b['id'] for b in badges]:
        badges.append({
            'id': 'goal_crusher',
            'name': 'Goal Crusher',
            'description': 'Completed your first goal',
            'icon': '🎯',
            'rarity': 'rare'
        })
    
    # XP Milestones
    xp_milestones = [100, 250, 500, 1000]
    for milestone in xp_milestones:
        badge_id = f'xp_{milestone}'
        if user_stats['xp'] >= milestone and badge_id not in [b['id'] for b in badges]:
            badges.append({
                'id': badge_id,
                'name': f'XP Master {milestone}',
                'description': f'Earned {milestone} XP',
                'icon': '⭐',
                'rarity': 'epic' if milestone >= 500 else 'rare'
            })

def get_user_stats(user_id):
    user_stats = user_data[user_id]
    total_tasks = len(user_stats['tasks'])
    completed_tasks = sum(1 for task in user_stats['tasks'] if task['completed'])
    productivity = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    # Generate recent achievements based on user activity
    recent_achievements = []
    
    # Check for recent goal completions
    if user_stats['completed_goals'] > 0:
        recent_achievements.append({
            'name': 'Goal Crusher',
            'description': f'Completed {user_stats["completed_goals"]} goals',
            'icon': '🎯',
            'xp': 25 * user_stats['completed_goals'],
            'time_ago': 'Recently',
            'color': 'from-blue-50 to-indigo-50',
            'border_color': 'border-blue-200',
            'bg_color': 'from-blue-400 to-indigo-500'
        })
    
    # Check for study time achievements
    if user_stats['total_study_time'] > 0:
        hours = user_stats['total_study_time'] / 60
        if hours >= 10:
            recent_achievements.append({
                'name': 'Study Champion',
                'description': f'Studied for {hours:.1f} hours',
                'icon': '📚',
                'xp': int(hours * 5),
                'time_ago': 'This week',
                'color': 'from-green-50 to-teal-50',
                'border_color': 'border-green-200',
                'bg_color': 'from-green-400 to-teal-500'
            })
    
    # Check for streak achievements
    if user_stats['study_streak'] > 0:
        recent_achievements.append({
            'name': 'Streak Master',
            'description': f'{user_stats["study_streak"]}-day study streak',
            'icon': '🔥',
            'xp': user_stats['study_streak'] * 10,
            'time_ago': 'Active',
            'color': 'from-purple-50 to-pink-50',
            'border_color': 'border-purple-200',
            'bg_color': 'from-purple-400 to-pink-500'
        })
    
    # Check for XP milestones
    if user_stats['xp'] >= 100:
        level = user_stats['xp'] // 100
        recent_achievements.append({
            'name': 'Level Up!',
            'description': f'Reached level {level}',
            'icon': '⭐',
            'xp': level * 50,
            'time_ago': 'Recently',
            'color': 'from-yellow-50 to-orange-50',
            'border_color': 'border-yellow-200',
            'bg_color': 'from-yellow-400 to-orange-500'
        })
    
    # Sort by XP (highest first) and limit to 4 most recent
    recent_achievements.sort(key=lambda x: x['xp'], reverse=True)
    recent_achievements = recent_achievements[:4]
    
    return {
        'xp': user_stats['xp'],
        'badges': user_stats['badges'],
        'total_study_time': user_stats['total_study_time'],
        'study_streak': user_stats['study_streak'],
        'completed_tasks': user_stats['completed_tasks'],
        'completed_goals': user_stats['completed_goals'],
        'productivity': round(productivity, 1),
        'total_tasks': total_tasks,
        'recent_achievements': recent_achievements
    }

if __name__ == '__main__':
    app.run(debug=True)