from flask import Flask, render_template, request, redirect, url_for, jsonify, session, abort
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from db import SimpleDB

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = os.environ.get('WM_SECRET') or 'dev-secret-key'
db = SimpleDB('data.json')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.before_request
def require_login():
    # allow static files, auth endpoints and registration/login APIs
    allowed = {
        'static', 'login', 'logout', 'register', 'index', 'api_register', 'api_login',
        'admin_dashboard', 'user_dashboard', 'first_admin'
    }
    ep = request.endpoint
    if ep in allowed or ep is None:
        return
    if not session.get('user'):
        return redirect(url_for('index'))

# Initialize sample data if missing
if db.get('training_modules') is None:
    db.set('training_modules', [
        {'id': 1, 'title': 'Segregation Basics'},
        {'id': 2, 'title': 'Home Composting'},
        {'id': 3, 'title': 'Re-use & Recycling'}
    ])
if db.get('facilities') is None:
    db.set('facilities', [
        {'name': 'Biomethanization Plant', 'city': 'Sample City'},
        {'name': 'Recycling Centre', 'city': 'Sample City'}
    ])
if db.get('vehicles') is None:
    db.set('vehicles', [
        {'id': 'veh-1', 'lat': 12.9716, 'lon': 77.5946, 'status': 'collecting'},
        {'id': 'veh-2', 'lat': 12.9750, 'lon': 77.5900, 'status': 'idle'}
    ])
if db.get('users') is None:
    # Start with empty users list - users will register themselves
    db.set('users', [])
if db.get('citizens') is None:
    # create default admin user (password: admin)
    db.set('citizens', [{'name': 'Admin', 'address': 'Sample Address', 'phone': 'admin'}])


def _current_user_role():
    uname = session.get('user')
    if not uname:
        return None
    users = db.get('users') or []
    u = next((x for x in users if x.get('username') == uname), None)
    return u.get('role') if u else None


def _current_user_name():
    uname = session.get('user')
    if not uname:
        return None
    citizens = db.get('citizens') or []
    c = next((x for x in citizens if x.get('phone') == uname), None)
    return c.get('name') if c else None


@app.context_processor
def inject_user():
    return {'current_user_name': _current_user_name()}


@app.context_processor
def inject_success_message():
    """Handle success messages"""
    success = request.args.get('success', None)
    success_message = None
    
    if success == 'report_submitted':
        success_message = " Great job! Your waste issue report has been successfully submitted to the admin. Thank you for helping keep our community clean!"
    
    return {'success': success, 'success_message': success_message}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    # Check for guest access parameter
    guest_access = request.args.get('guest', 'false').lower() == 'true'
    
    # Check for success messages
    success = request.args.get('success', None)
    
    # If guest access is requested, show guest content
    if guest_access:
        return render_template('index.html', guest_mode=True, success=success)
    
    # Require login before entering main app; show login landing if not logged in
    if not session.get('user'):
        return render_template('login.html', success=success)
    # Redirect based on role
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('user_dashboard'))


@app.route('/first-admin', methods=['GET', 'POST'])
def first_admin_setup():
    # Check if any admin already exists
    users = db.get('users') or []
    admin_exists = any(u.get('role') == 'admin' for u in users)
    
    if admin_exists:
        return render_template('first_admin.html', error='An admin account already exists. Please login instead.')
    
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '').strip()
        setup_key = request.form.get('setup_key', '').strip()
        
        # Validate required fields
        if not name:
            return render_template('first_admin.html', error='Name is required')
        if not phone:
            return render_template('first_admin.html', error='Phone number is required')
        if not password:
            return render_template('first_admin.html', error='Password is required')
        if not setup_key:
            return render_template('first_admin.html', error='Setup key is required')
        
        # Validate setup key
        expected_key = os.environ.get('WM_SETUP_KEY') or 'setup123'
        if setup_key != expected_key:
            return render_template('first_admin.html', error='Invalid setup key')
        
        # Validate phone number format (basic)
        if len(phone) < 10:
            return render_template('first_admin.html', error='Phone number must be at least 10 digits')
        
        # Check if user already exists
        if any(u.get('username') == name for u in users):
            return render_template('first_admin.html', error='An account with this name already exists')
        
        # Create first admin account
        user_data = {
            'username': name,
            'password': generate_password_hash(password),
            'role': 'admin'
        }
        users.append(user_data)
        db.set('users', users)
        
        # Create citizen profile
        citizen_data = {
            'name': name,
            'address': address,
            'phone': phone
        }
        db.insert('citizens', citizen_data)
        
        return render_template('first_admin.html', success='First admin account created successfully! You can now login as administrator.')
    
    return render_template('first_admin.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', '').strip()
        admin_key = request.form.get('admin_key', '').strip()
        
        # Get family relationship data
        relationship = request.form.get('relationship', '').strip()
        other_relationship = request.form.get('other_relationship', '').strip()
        family_head = request.form.get('family_head', '').strip()
        date_of_birth = request.form.get('date_of_birth', '').strip()
        
        # Validate required fields
        if not name:
            return render_template('register.html', error='Name is required')
        if not phone:
            return render_template('register.html', error='Phone number is required')
        if not password:
            return render_template('register.html', error='Password is required')
        if not role:
            return render_template('register.html', error='Account type is required')
        if not relationship:
            return render_template('register.html', error='Family relationship is required')
        if not date_of_birth:
            return render_template('register.html', error='Date of birth is required')
        
        # Validate phone number format (basic)
        if len(phone) < 10:
            return render_template('register.html', error='Phone number must be at least 10 digits')
        
        # Check if user already exists
        users = db.get('users') or []
        if any(u.get('username') == name for u in users):
            return render_template('register.html', error='An account with this name already exists')
        
        # Handle admin registration
        if role == 'admin':
            expected_key = os.environ.get('WM_ADMIN_KEY') or 'adminkey'
            if admin_key != expected_key:
                return render_template('register.html', error='Invalid admin authorization key')
        
        # Handle "Other" relationship validation
        if relationship == 'other' and not other_relationship:
            return render_template('register.html', error='Please specify the relationship')
        
        # Create user account
        user_data = {
            'username': name,
            'password': generate_password_hash(password),
            'role': role
        }
        users.append(user_data)
        db.set('users', users)
        
        # Create citizen profile with family information
        citizen_data = {
            'name': name,
            'address': address,
            'phone': phone,
            'relationship': relationship,
            'other_relationship': other_relationship,
            'family_head': family_head,
            'date_of_birth': date_of_birth
        }
        db.insert('citizens', citizen_data)
        
        return render_template('register.html', success=f'Account created successfully! You can now login as {role}.')
    
    return render_template('register.html')


@app.route('/trainings')
def trainings():
    modules = db.get('training_modules') or [
        {'id': 1, 'title': 'Segregation Basics'},
        {'id': 2, 'title': 'Home Composting'},
        {'id': 3, 'title': 'Re-use & Recycling'}
    ]
    return render_template('trainings.html', modules=modules)


@app.route('/shop', methods=['GET', 'POST'])
def shop():
    products = ['3-bin set', 'Compost kit', 'Safety gloves']
    return render_template('shop.html', products=products)


@app.route('/report', methods=['GET', 'POST'])
def report():
    if request.method == 'POST':
        area = request.form.get('area')
        locality = request.form.get('locality')
        landmark = request.form.get('landmark')
        note = request.form.get('note')
        file = request.files.get('photo')
        filename = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        rpt = {
            'area': area, 
            'locality': locality, 
            'landmark': landmark, 
            'note': note, 
            'photo': filename
        }
        db.insert('reports', rpt)
        return redirect(url_for('index', success='report_submitted'))
    return render_template('report.html')


@app.route('/facilities')
def facilities():
    facilities = db.get('facilities') or [
        {'name': 'Biomethanization Plant', 'city': 'Sample City'},
        {'name': 'Recycling Centre', 'city': 'Sample City'}
    ]
    return render_template('facilities.html', facilities=facilities)


@app.route('/api/data/<key>')
def api_data(key):
    return jsonify(db.get(key) or [])


# REST-like endpoints for frontend interaction
@app.route('/api/citizens', methods=['GET', 'POST'])
def api_citizens():
    if request.method == 'POST':
        payload = request.get_json() or {}
        db.insert('citizens', payload)
        return jsonify({'ok': True}), 201
    return jsonify(db.get('citizens') or [])


@app.route('/api/register', methods=['POST'])
def api_register():
    payload = request.get_json() or {}
    name = payload.get('name')
    address = payload.get('address')
    phone = payload.get('phone')
    password = payload.get('password')
    if not (name and phone and password):
        return jsonify({'error': 'name, phone and password required'}), 400
    users = db.get('users') or []
    if any(u.get('username') == phone for u in users):
        return jsonify({'error': 'user exists'}), 409
    # determine role: admin only if admin_key matches env var
    role = 'user'
    if payload.get('is_admin'):
        admin_key = (payload.get('admin_key') or '').strip()
        expected = os.environ.get('WM_ADMIN_KEY') or 'adminkey'
        if admin_key and admin_key == expected:
            role = 'admin'
        else:
            return jsonify({'error': 'invalid admin key'}), 403
    # create user
    users.append({'username': phone, 'password': generate_password_hash(password), 'role': role})
    db.set('users', users)
    # create citizen profile
    db.insert('citizens', {'name': name, 'address': address, 'phone': phone})
    return jsonify({'ok': True}), 201


@app.route('/api/login', methods=['POST'])
def api_login():
    payload = request.get_json() or {}
    username = payload.get('username')
    password = payload.get('password')
    if not (username and password):
        return jsonify({'error': 'username and password required'}), 400
    users = db.get('users') or []
    user = next((u for u in users if u.get('username') == username), None)
    if not user or not check_password_hash(user.get('password',''), password):
        return jsonify({'error': 'invalid credentials'}), 401
    session['user'] = username
    session['role'] = user.get('role', 'user')
    return jsonify({'ok': True}), 200


@app.route('/api/reports', methods=['GET', 'POST'])
def api_reports():
    if request.method == 'POST':
        payload = request.get_json() or {}
        db.insert('reports', payload)
        return jsonify({'ok': True}), 201
    return jsonify(db.get('reports') or [])


@app.route('/api/orders', methods=['GET', 'POST'])
def api_orders():
    if request.method == 'POST':
        payload = request.get_json() or {}
        db.insert('orders', payload)
        return jsonify({'ok': True}), 201
    return jsonify(db.get('orders') or [])


@app.route('/api/users')
def api_users():
    # only admin can view users
    if _current_user_role() != 'admin':
        return jsonify({'error': 'forbidden'}), 403
    users = db.get('users') or []
    out = [{'username': u.get('username'), 'role': u.get('role', 'user')} for u in users]
    return jsonify(out)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Get users from database
        users = db.get('users') or []
        
        # Find user by username
        user = next((u for u in users if u.get('username') == username), None)
        
        if user and check_password_hash(user.get('password',''), password):
            # Set session variables
            session['user'] = username
            session['role'] = user.get('role', 'user')
            
            # Redirect based on role
            if user.get('role') == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))
        
        # If we reach here, login failed
        return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)
    return redirect(url_for('index'))


@app.route('/api/facilities', methods=['GET', 'POST'])
def api_facilities():
    if request.method == 'POST':
        payload = request.get_json() or {}
        db.insert('facilities', payload)
        return jsonify({'ok': True}), 201
    return jsonify(db.get('facilities') or [])


@app.route('/api/trainings', methods=['GET', 'POST'])
def api_trainings():
    if request.method == 'POST':
        payload = request.get_json() or {}
        db.insert('training_modules', payload)
        return jsonify({'ok': True}), 201
    return jsonify(db.get('training_modules') or [])


@app.route('/api/vehicles')
def api_vehicles():
    return jsonify(db.get('vehicles') or [])

# Admin delete endpoints
@app.route('/api/citizens/<int:index>', methods=['DELETE'])
def api_delete_citizen(index):
    if _current_user_role() != 'admin':
        return jsonify({'error': 'forbidden'}), 403
    citizens = db.get('citizens') or []
    if 0 <= index < len(citizens):
        citizens.pop(index)
        db.set('citizens', citizens)
        return jsonify({'ok': True})
    return jsonify({'error': 'not found'}), 404


@app.route('/api/reports/<int:index>', methods=['DELETE'])
def api_delete_report(index):
    if _current_user_role() != 'admin':
        return jsonify({'error': 'forbidden'}), 403
    reports = db.get('reports') or []
    if 0 <= index < len(reports):
        reports.pop(index)
        db.set('reports', reports)
        return jsonify({'ok': True})
    return jsonify({'error': 'not found'}), 404


@app.route('/api/orders/<int:index>', methods=['DELETE'])
def api_delete_order(index):
    if _current_user_role() != 'admin':
        return jsonify({'error': 'forbidden'}), 403
    orders = db.get('orders') or []
    if 0 <= index < len(orders):
        orders.pop(index)
        db.set('orders', orders)
        return jsonify({'ok': True})
    return jsonify({'error': 'not found'}), 404


@app.route('/api/users/<username>', methods=['DELETE'])
def api_delete_user(username):
    if _current_user_role() != 'admin':
        return jsonify({'error': 'forbidden'}), 403
    users = db.get('users') or []
    users = [u for u in users if u.get('username') != username]
    db.set('users', users)
    return jsonify({'ok': True})


@app.route('/admin')
def admin():
    return redirect(url_for('login'))


@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('user') or session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html')


@app.route('/user/dashboard')
def user_dashboard():
    if not session.get('user') or session.get('role') not in ['user', 'admin']:
        return redirect(url_for('login'))
    return render_template('user_dashboard.html')


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    from flask import send_from_directory
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == '__main__':
    app.run(debug=True)