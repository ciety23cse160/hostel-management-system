# ============================================================
# Hostel Management System - Main Flask Application
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database.db import init_db, get_db_connection
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'hostel_secret_key_2024'  # Change this in production

# ─────────────────────────────────────────────
# Helper: Hash password
# ─────────────────────────────────────────────
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ─────────────────────────────────────────────
# Helper: Login required decorators
# ─────────────────────────────────────────────
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─────────────────────────────────────────────
# ROUTE: Home → redirect to login
# ─────────────────────────────────────────────
@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

# ─────────────────────────────────────────────
# ROUTE: Login
# ─────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        role     = request.form.get('role', 'student')
        hashed   = hash_password(password)

        conn = get_db_connection()

        if role == 'admin':
            admin = conn.execute(
                'SELECT * FROM admins WHERE username=? AND password=?',
                (username, hashed)
            ).fetchone()
            conn.close()
            if admin:
                session['user_id']  = admin['id']
                session['username'] = admin['username']
                session['role']     = 'admin'
                flash(f'Welcome back, {admin["username"]}!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid admin credentials.', 'danger')
        else:
            student = conn.execute(
                'SELECT * FROM students WHERE username=? AND password=?',
                (username, hashed)
            ).fetchone()
            conn.close()
            if student:
                session['user_id']  = student['id']
                session['username'] = student['username']
                session['role']     = 'student'
                flash(f'Welcome, {student["full_name"]}!', 'success')
                return redirect(url_for('student_dashboard'))
            else:
                flash('Invalid student credentials.', 'danger')

    return render_template('login.html')

# ─────────────────────────────────────────────
# ROUTE: Register (Student)
# ─────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        username  = request.form.get('username', '').strip()
        email     = request.form.get('email', '').strip()
        phone     = request.form.get('phone', '').strip()
        password  = request.form.get('password', '')
        course    = request.form.get('course', '').strip()
        hashed    = hash_password(password)

        conn = get_db_connection()
        existing = conn.execute(
            'SELECT id FROM students WHERE username=? OR email=?',
            (username, email)
        ).fetchone()

        if existing:
            conn.close()
            flash('Username or email already exists.', 'danger')
        else:
            conn.execute(
                '''INSERT INTO students (full_name, username, email, phone, password, course)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (full_name, username, email, phone, hashed, course)
            )
            conn.commit()
            conn.close()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))

    return render_template('register.html')

# ─────────────────────────────────────────────
# ROUTE: Logout
# ─────────────────────────────────────────────
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ═══════════════════════════════════════════
#  STUDENT ROUTES
# ═══════════════════════════════════════════

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('admin_dashboard'))

    conn    = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id=?', (session['user_id'],)).fetchone()

    # Room allocation
    room = conn.execute(
        '''SELECT r.* FROM rooms r
           JOIN allocations a ON r.id = a.room_id
           WHERE a.student_id=?''',
        (session['user_id'],)
    ).fetchone()

    # Fee status
    fee = conn.execute(
        'SELECT * FROM fees WHERE student_id=? ORDER BY id DESC LIMIT 1',
        (session['user_id'],)
    ).fetchone()

    # Complaints
    complaints = conn.execute(
        'SELECT * FROM complaints WHERE student_id=? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()

    conn.close()
    return render_template('student/dashboard.html',
                           student=student, room=room, fee=fee, complaints=complaints)

@app.route('/student/complaint', methods=['POST'])
@login_required
def submit_complaint():
    title       = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()

    if not title or not description:
        flash('Please fill in all complaint fields.', 'warning')
        return redirect(url_for('student_dashboard'))

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO complaints (student_id, title, description) VALUES (?, ?, ?)',
        (session['user_id'], title, description)
    )
    conn.commit()
    conn.close()
    flash('Complaint submitted successfully.', 'success')
    return redirect(url_for('student_dashboard'))

# ═══════════════════════════════════════════
#  ADMIN ROUTES
# ═══════════════════════════════════════════

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db_connection()

    total_students  = conn.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    total_rooms     = conn.execute('SELECT COUNT(*) FROM rooms').fetchone()[0]
    occupied_rooms  = conn.execute('SELECT COUNT(*) FROM allocations').fetchone()[0]
    available_rooms = total_rooms - occupied_rooms
    total_complaints= conn.execute("SELECT COUNT(*) FROM complaints WHERE status='Open'").fetchone()[0]
    fees_paid       = conn.execute("SELECT COUNT(*) FROM fees WHERE status='Paid'").fetchone()[0]
    fees_unpaid     = conn.execute("SELECT COUNT(*) FROM fees WHERE status='Unpaid'").fetchone()[0]

    recent_complaints = conn.execute(
        '''SELECT c.*, s.full_name FROM complaints c
           JOIN students s ON c.student_id = s.id
           ORDER BY c.created_at DESC LIMIT 5'''
    ).fetchall()

    conn.close()
    return render_template('admin/dashboard.html',
        total_students=total_students,
        total_rooms=total_rooms,
        occupied_rooms=occupied_rooms,
        available_rooms=available_rooms,
        total_complaints=total_complaints,
        fees_paid=fees_paid,
        fees_unpaid=fees_unpaid,
        recent_complaints=recent_complaints
    )

@app.route('/admin/students')
@admin_required
def admin_students():
    conn = get_db_connection()
    students = conn.execute(
        '''SELECT s.*, r.room_number, f.status as fee_status
           FROM students s
           LEFT JOIN allocations a ON s.id = a.student_id
           LEFT JOIN rooms r ON a.room_id = r.id
           LEFT JOIN fees f ON s.id = f.student_id
           ORDER BY s.id DESC'''
    ).fetchall()
    conn.close()
    return render_template('admin/students.html', students=students)

@app.route('/admin/rooms')
@admin_required
def admin_rooms():
    conn = get_db_connection()
    rooms = conn.execute(
        '''SELECT r.*,
                  CASE WHEN a.room_id IS NOT NULL THEN 'Occupied' ELSE 'Available' END as status,
                  s.full_name as occupant_name
           FROM rooms r
           LEFT JOIN allocations a ON r.id = a.room_id
           LEFT JOIN students s ON a.student_id = s.id
           ORDER BY r.room_number'''
    ).fetchall()

    # Unallocated students (for allocation form)
    unallocated = conn.execute(
        '''SELECT s.* FROM students s
           WHERE s.id NOT IN (SELECT student_id FROM allocations)'''
    ).fetchall()

    available = conn.execute(
        '''SELECT r.* FROM rooms r
           WHERE r.id NOT IN (SELECT room_id FROM allocations)'''
    ).fetchall()

    conn.close()
    return render_template('admin/rooms.html', rooms=rooms,
                           unallocated=unallocated, available=available)

@app.route('/admin/allocate', methods=['POST'])
@admin_required
def allocate_room():
    student_id = request.form.get('student_id')
    room_id    = request.form.get('room_id')

    conn = get_db_connection()
    # Check if student already allocated
    existing = conn.execute(
        'SELECT id FROM allocations WHERE student_id=?', (student_id,)
    ).fetchone()
    room_taken = conn.execute(
        'SELECT id FROM allocations WHERE room_id=?', (room_id,)
    ).fetchone()

    if existing:
        flash('Student already has a room allocated.', 'warning')
    elif room_taken:
        flash('Room is already occupied.', 'warning')
    else:
        conn.execute(
            'INSERT INTO allocations (student_id, room_id) VALUES (?, ?)',
            (student_id, room_id)
        )
        # Create fee entry for this student if not exists
        fee_exists = conn.execute(
            'SELECT id FROM fees WHERE student_id=?', (student_id,)
        ).fetchone()
        if not fee_exists:
            conn.execute(
                "INSERT INTO fees (student_id, amount, status) VALUES (?, 5000, 'Unpaid')",
                (student_id,)
            )
        conn.commit()
        flash('Room allocated successfully!', 'success')

    conn.close()
    return redirect(url_for('admin_rooms'))

@app.route('/admin/deallocate/<int:student_id>')
@admin_required
def deallocate_room(student_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM allocations WHERE student_id=?', (student_id,))
    conn.commit()
    conn.close()
    flash('Room deallocated.', 'info')
    return redirect(url_for('admin_rooms'))

@app.route('/admin/fees')
@admin_required
def admin_fees():
    conn = get_db_connection()
    fees = conn.execute(
        '''SELECT f.*, s.full_name, s.username, s.course
           FROM fees f
           JOIN students s ON f.student_id = s.id
           ORDER BY f.id DESC'''
    ).fetchall()
    conn.close()
    return render_template('admin/fees.html', fees=fees)

@app.route('/admin/fee/update/<int:fee_id>', methods=['POST'])
@admin_required
def update_fee(fee_id):
    status = request.form.get('status')
    conn   = get_db_connection()
    conn.execute('UPDATE fees SET status=? WHERE id=?', (status, fee_id))
    conn.commit()
    conn.close()
    flash(f'Fee status updated to {status}.', 'success')
    return redirect(url_for('admin_fees'))

@app.route('/admin/complaints')
@admin_required
def admin_complaints():
    conn = get_db_connection()
    complaints = conn.execute(
        '''SELECT c.*, s.full_name, s.username
           FROM complaints c
           JOIN students s ON c.student_id = s.id
           ORDER BY c.created_at DESC'''
    ).fetchall()
    conn.close()
    return render_template('admin/complaints.html', complaints=complaints)

@app.route('/admin/complaint/resolve/<int:complaint_id>')
@admin_required
def resolve_complaint(complaint_id):
    conn = get_db_connection()
    conn.execute("UPDATE complaints SET status='Resolved' WHERE id=?", (complaint_id,))
    conn.commit()
    conn.close()
    flash('Complaint marked as resolved.', 'success')
    return redirect(url_for('admin_complaints'))

# ─────────────────────────────────────────────
# Run the app
# ─────────────────────────────────────────────
if __name__ == '__main__':
    # Initialize the database on first run
    init_db()
    app.run(debug=True, port=5000)
