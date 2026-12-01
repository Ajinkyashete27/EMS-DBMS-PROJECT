import streamlit as st
import sqlite3
import hashlib
import pandas as pd

st.set_page_config(page_title="Employee Management System (DBMS)", layout="wide")

# ==========================================
# 1. DATABASE LAYER (SQLite)
# ==========================================
def get_connection():
    conn = sqlite3.connect("ems_web.sqlite", check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Admin'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
            dept_name TEXT NOT NULL UNIQUE,
            location TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            job_title TEXT NOT NULL,
            salary REAL NOT NULL CHECK (salary > 0),
            hire_date TEXT NOT NULL,
            dept_id INTEGER,
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE SET NULL
        )
    """)

    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        cur.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ("admin", hash_password("admin123")))

    if cur.execute("SELECT COUNT(*) FROM departments").fetchone()[0] == 0:
        cur.executemany("INSERT INTO departments (dept_name, location) VALUES (?, ?)", [
            ("Engineering", "Pune"),
            ("Human Resources", "Mumbai"),
            ("Finance", "Bengaluru"),
            ("Marketing", "Hyderabad")
        ])

    if cur.execute("SELECT COUNT(*) FROM employees").fetchone()[0] == 0:
        cur.executemany("""
            INSERT INTO employees (full_name, email, job_title, salary, hire_date, dept_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            ("Aarav Sharma", "aarav.sharma@company.com", "Software Engineer", 85000.00, "2025-06-15", 1),
            ("Priya Deshmukh", "priya.d@company.com", "Senior Developer", 110000.00, "2024-03-10", 1),
            ("Rohan Kulkarni", "rohan.k@company.com", "HR Specialist", 62000.00, "2025-08-01", 2),
            ("Sneha Patil", "sneha.patil@company.com", "Financial Analyst", 78000.00, "2025-01-20", 3),
            ("Vikram Joshi", "vikram.j@company.com", "Marketing Lead", 72000.00, "2026-02-11", 4)
        ])
    conn.commit()

init_db()
conn = get_connection()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

# ==========================================
# 2. LOGIN & REGISTRATION SCREEN
# ==========================================
if not st.session_state.logged_in:
    st.title("Employee Management System (DBMS)")
    st.subheader("Portal Login")
    col1, col2 = st.columns(2)
    with col1:
        username = st.text_input("Username", value="admin")
        password = st.text_input("Password", value="admin123", type="password")
        c1, c2 = st.columns(2)
        if c1.button("Login", use_container_width=True):
            row = conn.execute(
                "SELECT * FROM users WHERE username = ? AND password_hash = ?",
                (username.strip(), hash_password(password.strip()))
            ).fetchone()
            if row:
                st.session_state.logged_in = True
                st.session_state.username = username.strip()
                st.rerun()
            else:
                st.error("Invalid username or password.")
        if c2.button("Register User", use_container_width=True):
            if username.strip() and password.strip():
                try:
                    conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                                 (username.strip(), hash_password(password.strip())))
                    conn.commit()
                    st.success(f"User '{username}' registered! Click Login.")
                except sqlite3.IntegrityError:
                    st.error("Username already exists.")
            else:
                st.warning("Enter both username and password.")
    st.stop()

# ==========================================
# 3. MAIN DASHBOARD & DBMS FEATURES
# ==========================================
top1, top2 = st.columns(2)
with top1:
    st.title("Employee Management System")
    st.caption(f"Logged in as: **{st.session_state.username}**")
with top2:
    st.write("")
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

tab1, tab2, tab3, tab4 = st.tabs([
    "Employee Records (CRUD)",
    "SQL Reports (JOIN & GROUP BY)",
    "ER Diagram",
    "Normalization (1NF - BCNF)"
])

with tab1:
    depts = conn.execute("SELECT dept_id, dept_name FROM departments").fetchall()
    dept_map = {f"{name} (ID:{did})": did for did, name in depts}

    with st.expander("Add New Employee", expanded=True):
        with st.form("add_emp_form", clear_on_submit=True):
            f1, f2, f3 = st.columns(3)
            name = f1.text_input("Full Name")
            email = f2.text_input("Email")
            title = f3.text_input("Job Title")
            f4, f5, f6 = st.columns(3)
            salary = f4.number_input("Salary", min_value=1000.0, value=50000.0, step=1000.0)
            hire_date = f5.date_input("Hire Date")
            dept_choice = f6.selectbox("Department", list(dept_map.keys()))
            if st.form_submit_button("Add Employee"):
                try:
                    conn.execute("""
                        INSERT INTO employees (full_name, email, job_title, salary, hire_date, dept_id)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (name, email, title, salary, str(hire_date), dept_map[dept_choice]))
                    conn.commit()
                    st.success("Employee added!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Database Error: {e}")

    st.subheader("Current Employees (LEFT JOIN Query)")
    df = pd.read_sql_query("""
        SELECT e.emp_id AS ID, e.full_name AS Name, e.email AS Email,
               e.job_title AS Role, e.salary AS Salary, e.hire_date AS Hire_Date,
               d.dept_name AS Department
        FROM employees e
        LEFT JOIN departments d ON e.dept_id = d.dept_id
    """, conn)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if not df.empty:
        st.subheader("Update or Delete Employee")
        emp_options = {f"{row['ID']} - {row['Name']}": row['ID'] for _, row in df.iterrows()}
        selected_label = st.selectbox("Select Employee", list(emp_options.keys()))
        sel_id = emp_options[selected_label]
        u1, u2 = st.columns(2)
        new_salary = u1.number_input("New Salary", min_value=1000.0, value=60000.0, step=1000.0)
        if u1.button("Update Salary"):
            conn.execute("UPDATE employees SET salary = ? WHERE emp_id = ?", (new_salary, sel_id))
            conn.commit()
            st.success("Salary updated!")
            st.rerun()
        if u2.button("Delete Employee"):
            conn.execute("DELETE FROM employees WHERE emp_id = ?", (sel_id,))
            conn.commit()
            st.warning("Employee deleted.")
            st.rerun()

with tab2:
    st.subheader("Department Salary Summary (GROUP BY & Aggregate)")
    rep_df = pd.read_sql_query("""
        SELECT d.dept_name AS Department, d.location AS Location,
               COUNT(e.emp_id) AS Total_Employees,
               ROUND(IFNULL(AVG(e.salary), 0), 2) AS Avg_Salary
        FROM departments d
        LEFT JOIN employees e ON d.dept_id = e.dept_id
        GROUP BY d.dept_id
    """, conn)
    st.dataframe(rep_df, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Entity-Relationship (ER) Diagram")
    st.graphviz_chart("""
        digraph ER {
            rankdir=LR;
            node [shape=record, style=filled, fontname="Helvetica"];
            EMPLOYEES [fillcolor="#dbeafe", label="{EMPLOYEES|PK emp_id : INT\\l full_name : VARCHAR\\l UQ email : VARCHAR\\l job_title : VARCHAR\\l salary : DECIMAL\\l hire_date : DATE\\l FK dept_id : INT\\l}"];
            WORKS_IN [shape=diamond, fillcolor="#fef3c7", label="WORKS_IN"];
            DEPARTMENTS [fillcolor="#dcfce7", label="{DEPARTMENTS|PK dept_id : INT\\l UQ dept_name : VARCHAR\\l location : VARCHAR\\l}"];
            USERS [fillcolor="#f3e8ff", label="{USERS|PK user_id : INT\\l UQ username : VARCHAR\\l password_hash : VARCHAR\\l role : VARCHAR\\l}"];
            EMPLOYEES -> WORKS_IN [label="N (Partial)"];
            WORKS_IN -> DEPARTMENTS [label="1 (Partial)"];
        }
    """)

with tab4:
    st.subheader("Database Normalization (1NF to BCNF)")
    st.markdown("""
    - **Initial Relation:** `EMP_DEPT_RAW(emp_id, full_name, email, job_title, salary, hire_date, dept_id, dept_name, location)`
    - **1NF (First Normal Form):** All attributes store atomic, single values with no repeating groups.
    - **2NF (Second Normal Form):** Single-column primary key (`emp_id`), so no partial dependencies exist.
    - **3NF (Third Normal Form):** Removed transitive dependency (`emp_id -> dept_id -> dept_name, location`) by decomposing into `DEPARTMENTS`, `EMPLOYEES`, and `USERS`.
    - **BCNF (Boyce-Codd Normal Form):** Every determinant (`dept_id`, `dept_name`, `emp_id`, `email`, `user_id`, `username`) is a candidate key.
    """)