import os, sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, flash, session, abort, send_from_directory
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'data', 'site.db')

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['DATABASE'] = DB_PATH

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        os.makedirs(os.path.join(BASE_DIR, 'data'), exist_ok=True)
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    with app.open_resource('schema.sql', mode='r', encoding='utf-8') as f:
        db.executescript(f.read())
    db.commit()

@app.cli.command('init-db')
def init_db_command():
    """Initialize the database."""
    init_db()
    print('Initialized the database.')

# Simple auth decorator for admin
def check_auth(username, password):
    admin_user = os.environ.get('ADMIN_USER', 'admin')
    admin_pass = os.environ.get('ADMIN_PASS', 'changeme')
    return username == admin_user and password == admin_pass

def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return app.response_class(
                'Could not verify your access level for that URL.\n'
                'You have to login with proper credentials', 401,
                {'WWW-Authenticate': 'Basic realm="Login Required"'})
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    db = get_db()
    cur = db.execute('SELECT * FROM events ORDER BY date DESC')
    events = cur.fetchall()
    return render_template('index.html', events=events)

@app.route('/event/<int:event_id>')
def event_detail(event_id):
    db = get_db()
    cur = db.execute('SELECT * FROM events WHERE id=?', (event_id,))
    event = cur.fetchone()
    if not event:
        abort(404)
    cur = db.execute('SELECT * FROM registrations WHERE event_id=? ORDER BY created_at DESC', (event_id,))
    regs = cur.fetchall()
    return render_template('event.html', event=event, regs=regs)

@app.route('/register/<int:event_id>', methods=['POST'])
def register(event_id):
    name = request.form.get('name','').strip()
    phone = request.form.get('phone','').strip()
    remarks = request.form.get('remarks','').strip()
    if not name or not phone:
        flash('请填写姓名与联系方式')
        return redirect(url_for('event_detail', event_id=event_id))
    db = get_db()
    db.execute('INSERT INTO registrations (event_id, name, phone, remarks) VALUES (?,?,?,?)',
               (event_id, name, phone, remarks))
    db.commit()
    flash('报名成功！我们会联系您。')
    return redirect(url_for('event_detail', event_id=event_id))

# Admin pages
@app.route('/admin')
@requires_auth
def admin_index():
    db = get_db()
    cur = db.execute('SELECT * FROM events ORDER BY date DESC')
    events = cur.fetchall()
    return render_template('admin.html', events=events)

@app.route('/admin/new', methods=['POST'])
@requires_auth
def admin_new_event():
    title = request.form.get('title','').strip()
    date = request.form.get('date','').strip()
    location = request.form.get('location','').strip()
    description = request.form.get('description','').strip()
    if not title or not date:
        flash('请填写活动标题与日期')
        return redirect(url_for('admin_index'))
    db = get_db()
    db.execute('INSERT INTO events (title, date, location, description) VALUES (?,?,?,?)',
               (title, date, location, description))
    db.commit()
    return redirect(url_for('admin_index'))

@app.route('/admin/registrations/<int:event_id>')
@requires_auth
def admin_regs(event_id):
    db = get_db()
    cur = db.execute('SELECT * FROM registrations WHERE event_id=? ORDER BY created_at DESC', (event_id,))
    regs = cur.fetchall()
    return render_template('admin_regs.html', regs=regs, event_id=event_id)

# simple static file for robots.txt for clarity
@app.route('/robots.txt')
def robots():
    return "User-agent: *\nDisallow:\n", 200, {'Content-Type': 'text/plain'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
