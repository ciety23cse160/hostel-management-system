# 🏠 Hostel Management System

A complete full-stack web application for managing student hostel accommodation, built with **Python Flask** + **SQLite**.

---

## ✨ Features

| Module | Details |
|--------|---------|
| **Authentication** | Student & Admin login, Student registration, Session management |
| **Student Dashboard** | Profile, room info, fee status, submit/view complaints |
| **Admin Dashboard** | Stats overview, occupancy chart, recent complaints |
| **Room Management** | View all rooms, allocate/deallocate rooms to students |
| **Fee Management** | Mark fees as Paid/Unpaid, view all fee records |
| **Complaint System** | Students submit, admins view & resolve complaints |

---

## 📁 Project Structure

```
hostel_management/
├── app.py                  ← Flask application (all routes)
├── requirements.txt        ← Python dependencies
├── README.md
│
├── database/
│   ├── __init__.py
│   ├── db.py               ← DB init, schema, seed data
│   └── hostel.db           ← SQLite DB (auto-created on first run)
│
├── templates/
│   ├── base.html           ← Layout with sidebar
│   ├── login.html
│   ├── register.html
│   ├── student/
│   │   └── dashboard.html
│   └── admin/
│       ├── dashboard.html
│       ├── students.html
│       ├── rooms.html
│       ├── fees.html
│       └── complaints.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

---

## 🚀 Setup Instructions

### 1. Clone / Download the Project

```bash
# If using git:
git clone <repo-url>
cd hostel_management

# Or just extract the ZIP and cd into the folder
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Activate (Windows):
venv\Scripts\activate

# Activate (Mac/Linux):
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

The app starts at **http://localhost:5000**

> The database (`hostel.db`) is created automatically on first run with sample data.

---

## 🔑 Demo Credentials

| Role    | Username | Password  |
|---------|----------|-----------|
| Admin   | `admin`  | `admin123`|
| Student | `ravi`   | `ravi123` |
| Student | `priya`  | `priya123`|
| Student | `arun`   | `arun123` |
| Student | `sneha`  | `sneha123`|

---

## 🗄️ Database Schema

### `admins`
| Column   | Type    | Notes          |
|----------|---------|----------------|
| id       | INTEGER | Primary key    |
| username | TEXT    | Unique         |
| password | TEXT    | SHA-256 hashed |
| email    | TEXT    |                |

### `students`
| Column    | Type     |
|-----------|----------|
| id        | INTEGER  |
| full_name | TEXT     |
| username  | TEXT     |
| email     | TEXT     |
| phone     | TEXT     |
| password  | TEXT     |
| course    | TEXT     |
| created_at| DATETIME |

### `rooms`
| Column      | Type    |
|-------------|---------|
| id          | INTEGER |
| room_number | TEXT    |
| floor       | INTEGER |
| type        | TEXT    |
| amenities   | TEXT    |

### `allocations`
| Column       | Type     |
|--------------|----------|
| id           | INTEGER  |
| student_id   | INTEGER  |
| room_id      | INTEGER  |
| allocated_at | DATETIME |

### `fees`
| Column     | Type    |
|------------|---------|
| id         | INTEGER |
| student_id | INTEGER |
| amount     | REAL    |
| status     | TEXT    |
| due_date   | TEXT    |
| updated_at | DATETIME|

### `complaints`
| Column      | Type     |
|-------------|----------|
| id          | INTEGER  |
| student_id  | INTEGER  |
| title       | TEXT     |
| description | TEXT     |
| status      | TEXT     |
| created_at  | DATETIME |

---

## 📌 Notes

- Passwords are hashed with **SHA-256** before storage
- Room allocation prevents duplicates (one student ↔ one room)
- Fee record is auto-created when a room is allocated
- Mobile-responsive design with sidebar toggle

---

## 🛠️ Tech Stack

- **Backend**: Python 3.x, Flask 3.x
- **Database**: SQLite (via Python's built-in `sqlite3`)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Icons**: Feather Icons (CDN)
- **Fonts**: Syne + DM Sans (Google Fonts)
