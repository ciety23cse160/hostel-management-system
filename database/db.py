# ============================================================
# database/db.py – SQLite setup, schema, and dummy data
# ============================================================

import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'hostel.db')

def get_db_connection():
    """Return a new SQLite connection with Row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    """Create all tables and seed sample data if DB is fresh."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # ── Table: admins ──────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email    TEXT
        )
    ''')

    # ── Table: students ────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name  TEXT NOT NULL,
            username   TEXT UNIQUE NOT NULL,
            email      TEXT UNIQUE NOT NULL,
            phone      TEXT,
            password   TEXT NOT NULL,
            course     TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ── Table: rooms ───────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE NOT NULL,
            floor       INTEGER,
            type        TEXT DEFAULT 'Single',   -- Single/Double/Triple
            amenities   TEXT
        )
    ''')

    # ── Table: allocations ─────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS allocations (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id    INTEGER UNIQUE NOT NULL,
            room_id       INTEGER UNIQUE NOT NULL,
            allocated_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (room_id)    REFERENCES rooms(id)
        )
    ''')

    # ── Table: fees ────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fees (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount     REAL DEFAULT 5000,
            status     TEXT DEFAULT 'Unpaid',   -- Paid/Unpaid
            due_date   TEXT DEFAULT '2024-12-31',
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    ''')

    # ── Table: complaints ──────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  INTEGER NOT NULL,
            title       TEXT NOT NULL,
            description TEXT NOT NULL,
            status      TEXT DEFAULT 'Open',    -- Open/Resolved
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    ''')

    conn.commit()

    # ── Seed data only if tables are empty ─────────────
    admin_count = cursor.execute('SELECT COUNT(*) FROM admins').fetchone()[0]
    if admin_count == 0:
        _seed_data(cursor, conn)

    conn.close()
    print("✅  Database initialized successfully.")

def _seed_data(cursor, conn):
    """Insert sample/dummy data for demonstration."""

    # Admin account (username: admin / password: admin123)
    cursor.execute(
        "INSERT INTO admins (username, password, email) VALUES (?, ?, ?)",
        ('admin', hash_password('admin123'), 'admin@hostel.com')
    )

    # Sample students
    students = [
        ('Ravi Kumar',    'ravi',    'ravi@email.com',    '9876543210', hash_password('ravi123'),    'B.Tech CSE'),
        ('Priya Sharma',  'priya',   'priya@email.com',   '9876543211', hash_password('priya123'),   'B.Tech ECE'),
        ('Arun Reddy',    'arun',    'arun@email.com',    '9876543212', hash_password('arun123'),    'B.Tech MECH'),
        ('Sneha Patel',   'sneha',   'sneha@email.com',   '9876543213', hash_password('sneha123'),   'B.Sc IT'),
        ('Kiran Babu',    'kiran',   'kiran@email.com',   '9876543214', hash_password('kiran123'),   'MCA'),
        ('Deepa Nair',    'deepa',   'deepa@email.com',   '9876543215', hash_password('deepa123'),   'B.Tech CSE'),
        ('Suresh Yadav',  'suresh',  'suresh@email.com',  '9876543216', hash_password('suresh123'),  'B.Tech Civil'),
        ('Anita Verma',   'anita',   'anita@email.com',   '9876543217', hash_password('anita123'),   'MBA'),
    ]
    cursor.executemany(
        "INSERT INTO students (full_name,username,email,phone,password,course) VALUES (?,?,?,?,?,?)",
        students
    )

    # Sample rooms (3 floors, mixed types)
    rooms = [
        ('101', 1, 'Single',  'WiFi, AC, Attached Bathroom'),
        ('102', 1, 'Double',  'WiFi, Fan, Common Bathroom'),
        ('103', 1, 'Double',  'WiFi, Fan, Common Bathroom'),
        ('104', 1, 'Triple',  'WiFi, Fan, Common Bathroom'),
        ('201', 2, 'Single',  'WiFi, AC, Attached Bathroom'),
        ('202', 2, 'Double',  'WiFi, AC, Common Bathroom'),
        ('203', 2, 'Double',  'WiFi, Fan, Common Bathroom'),
        ('204', 2, 'Triple',  'WiFi, Fan, Common Bathroom'),
        ('301', 3, 'Single',  'WiFi, AC, Attached Bathroom'),
        ('302', 3, 'Double',  'WiFi, AC, Common Bathroom'),
        ('303', 3, 'Single',  'WiFi, Fan, Common Bathroom'),
        ('304', 3, 'Triple',  'WiFi, Fan, Common Bathroom'),
    ]
    cursor.executemany(
        "INSERT INTO rooms (room_number, floor, type, amenities) VALUES (?,?,?,?)",
        rooms
    )

    conn.commit()

    # Allocate first 4 students to first 4 rooms
    for i in range(1, 5):
        cursor.execute(
            "INSERT INTO allocations (student_id, room_id) VALUES (?, ?)", (i, i)
        )
        # Add fee entries
        status = 'Paid' if i % 2 == 0 else 'Unpaid'
        cursor.execute(
            "INSERT INTO fees (student_id, amount, status) VALUES (?, ?, ?)",
            (i, 5000, status)
        )

    # Fees for unallocated students too
    for i in range(5, 9):
        cursor.execute(
            "INSERT INTO fees (student_id, amount, status) VALUES (?, ?, ?)",
            (i, 5000, 'Unpaid')
        )

    # Sample complaints
    complaints = [
        (1, 'Water Leakage', 'There is water leakage in the bathroom ceiling.', 'Open'),
        (2, 'WiFi Issue',    'WiFi connectivity is very slow in room 102.',      'Resolved'),
        (3, 'AC Not Working','The AC in room 201 stopped working yesterday.',    'Open'),
        (1, 'Noisy Neighbours','Students in the next room are very noisy at night.','Open'),
        (4, 'Cleaning Issue','Room was not cleaned for 3 days.',                 'Open'),
    ]
    cursor.executemany(
        "INSERT INTO complaints (student_id, title, description, status) VALUES (?,?,?,?)",
        complaints
    )

    conn.commit()
    print("✅  Sample data seeded.")
