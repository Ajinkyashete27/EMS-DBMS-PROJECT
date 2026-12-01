import tkinter as tk
from tkinter import scrolledtext

def show_er_diagram(parent):
    win = tk.Toplevel(parent)
    win.title("ER Diagram - Employee Management System")
    win.geometry("880x500")
    win.configure(bg="white")

    tk.Label(win, text="Entity-Relationship (ER) Diagram", font=("Segoe UI", 14, "bold"), bg="white", fg="#1e293b").pack(pady=10)

    canvas = tk.Canvas(win, width=840, height=420, bg="#f8fafc", highlightthickness=1, highlightbackground="#cbd5e1")
    canvas.pack(padx=20, pady=5)

    # --- Entity 1: EMPLOYEES (Left) ---
    canvas.create_rectangle(40, 80, 270, 320, fill="#dbeafe", outline="#2563eb", width=2)
    canvas.create_rectangle(40, 80, 270, 115, fill="#2563eb", outline="#2563eb")
    canvas.create_text(155, 97, text="EMPLOYEES", fill="white", font=("Segoe UI", 11, "bold"))

    emp_attrs = [
        "PK  emp_id (INT)",
        "      full_name (VARCHAR)",
        "UQ email (VARCHAR)",
        "      job_title (VARCHAR)",
        "      salary (DECIMAL)",
        "      hire_date (DATE)",
        "FK  dept_id (INT)"
    ]
    for i, attr in enumerate(emp_attrs):
        canvas.create_text(55, 135 + i * 25, text=attr, anchor="w", font=("Consolas", 10), fill="#0f172a")

    # --- Relationship Diamond: WORKS_IN (Center) ---
    canvas.create_polygon(420, 145, 500, 195, 420, 245, 340, 195, fill="#fef3c7", outline="#d97706", width=2)
    canvas.create_text(420, 195, text="WORKS_IN", font=("Segoe UI", 10, "bold"), fill="#92400e")

    # Connecting Lines + Cardinality & Participation
    canvas.create_line(270, 195, 340, 195, width=2, fill="#334155")
    canvas.create_text(305, 180, text="N (Partial)", font=("Segoe UI", 9, "bold"), fill="#dc2626")

    canvas.create_line(500, 195, 570, 195, width=2, fill="#334155")
    canvas.create_text(535, 180, text="1 (Partial)", font=("Segoe UI", 9, "bold"), fill="#dc2626")

    # --- Entity 2: DEPARTMENTS (Right) ---
    canvas.create_rectangle(570, 110, 800, 270, fill="#dcfce7", outline="#16a34a", width=2)
    canvas.create_rectangle(570, 110, 800, 145, fill="#16a34a", outline="#16a34a")
    canvas.create_text(685, 127, text="DEPARTMENTS", fill="white", font=("Segoe UI", 11, "bold"))

    dept_attrs = [
        "PK  dept_id (INT)",
        "UQ dept_name (VARCHAR)",
        "      location (VARCHAR)"
    ]
    for i, attr in enumerate(dept_attrs):
        canvas.create_text(585, 168 + i * 28, text=attr, anchor="w", font=("Consolas", 10), fill="#0f172a")

    # --- Entity 3: USERS (Bottom Center) ---
    canvas.create_rectangle(305, 285, 535, 405, fill="#f3e8ff", outline="#7c3aed", width=2)
    canvas.create_rectangle(305, 285, 535, 315, fill="#7c3aed", outline="#7c3aed")
    canvas.create_text(420, 300, text="USERS (Auth)", fill="white", font=("Segoe UI", 10, "bold"))

    user_attrs = [
        "PK  user_id (INT)",
        "UQ username (VARCHAR)",
        "      password_hash, role"
    ]
    for i, attr in enumerate(user_attrs):
        canvas.create_text(320, 333 + i * 22, text=attr, anchor="w", font=("Consolas", 9), fill="#0f172a")


def show_normalization(parent):
    win = tk.Toplevel(parent)
    win.title("Database Normalization (1NF to BCNF)")
    win.geometry("760x520")
    win.configure(bg="#f8fafc")

    tk.Label(win, text="Step-by-Step Database Normalization", font=("Segoe UI", 14, "bold"), bg="#f8fafc", fg="#1e293b").pack(pady=10)

    text_area = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 10), bg="white", fg="#0f172a", padx=15, pady=15)
    text_area.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    norm_content = """====================================================================
INITIAL UNNORMALIZED RELATION
====================================================================
EMP_DEPT_RAW(emp_id, full_name, email, job_title, salary, hire_date, dept_id, dept_name, location)

Candidate Keys:
  - emp_id (Primary Key)
  - email  (Unique Alternate Key)

Functional Dependencies (FDs):
  - FD1: emp_id -> full_name, email, job_title, salary, hire_date, dept_id
  - FD2: dept_id -> dept_name, location

--------------------------------------------------------------------
1. FIRST NORMAL FORM (1NF)
--------------------------------------------------------------------
Rule: Every attribute must contain atomic (single) values; no repeating groups.
Result: All columns store single indivisible values per row.
Status: Satisfied (1NF).

--------------------------------------------------------------------
2. SECOND NORMAL FORM (2NF)
--------------------------------------------------------------------
Rule: Must be in 1NF and have no partial dependency on a composite key.
Result: The primary key (emp_id) is a single attribute (not composite), so partial dependencies cannot occur.
Status: Satisfied (2NF).

--------------------------------------------------------------------
3. THIRD NORMAL FORM (3NF)
--------------------------------------------------------------------
Rule: Must be in 2NF and have NO transitive dependencies (non-key -> non-key).
Problem: dept_name and location depend on dept_id (emp_id -> dept_id -> dept_name, location), causing update/insertion anomalies.

Decomposition into 3NF Tables:
  1) DEPARTMENTS(dept_id [PK], dept_name [UNIQUE], location)
  2) EMPLOYEES(emp_id [PK], full_name, email [UNIQUE], job_title, salary, hire_date, dept_id [FK])
  3) USERS(user_id [PK], username [UNIQUE], password_hash, role)

--------------------------------------------------------------------
4. BOYCE-CODD NORMAL FORM (BCNF)
--------------------------------------------------------------------
Rule: For every non-trivial dependency X -> Y, X must be a superkey.
Verification:
  - In DEPARTMENTS: dept_id and dept_name are candidate keys.
  - In EMPLOYEES:   emp_id and email are candidate keys.
  - In USERS:       user_id and username are candidate keys.
Status: All relations are strictly in BCNF.
"""
    text_area.insert(tk.END, norm_content)
    text_area.config(state="disabled")