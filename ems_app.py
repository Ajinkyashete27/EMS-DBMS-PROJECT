import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib 
from dbms_docs import show_er_diagram,show_normalization

# ==========================================
# PART 1: DATABASE LAYER (SQLite)
# ==========================================
class Database:
    def __init__(self):
        self.conn = sqlite3.connect("ems_desktop.sqlite")
        self.cursor = self.conn.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON;")
        self.create_tables()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'Admin'
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
                dept_name TEXT NOT NULL UNIQUE,
                location TEXT NOT NULL
            )
        """)
        self.cursor.execute("""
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

        # Create default admin user if table is empty
        self.cursor.execute("SELECT COUNT(*) FROM users")
        if self.cursor.fetchone()[0] == 0:
            default_pw = self.hash_password("admin123")
            self.cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ("admin", default_pw))

        # Create default departments if table is empty
        self.cursor.execute("SELECT COUNT(*) FROM departments")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.executemany("INSERT INTO departments (dept_name, location) VALUES (?, ?)", [
                ("Engineering", "Pune"),
                ("Human Resources", "Mumbai"),
                ("Finance", "Bengaluru")
            ])
            # Create default departments if table is empty
        self.cursor.execute("SELECT COUNT(*) FROM departments")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.executemany("INSERT INTO departments (dept_name, location) VALUES (?, ?)", [
                ("Engineering", "Pune"),
                ("Human Resources", "Mumbai"),
                ("Finance", "Bengaluru"),
                ("Marketing", "Hyderabad")
            ])

        # Create default employees (matching data.sql) if table is empty
        self.cursor.execute("SELECT COUNT(*) FROM employees")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.executemany("""
                INSERT INTO employees (full_name, email, job_title, salary, hire_date, dept_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                ("Aarav Sharma", "aarav.sharma@company.com", "Software Engineer", 85000.00, "2025-06-15", 1),
                ("Priya Deshmukh", "priya.d@company.com", "Senior Developer", 110000.00, "2024-03-10", 1),
                ("Rohan Kulkarni", "rohan.k@company.com", "HR Specialist", 62000.00, "2025-08-01", 2),
                ("Sneha Patil", "sneha.patil@company.com", "Financial Analyst", 78000.00, "2025-01-20", 3),
                ("Vikram Joshi", "vikram.j@company.com", "Marketing Lead", 72000.00, "2026-02-11", 4)
            ])

        self.conn.commit()
        self.conn.commit()

    def verify_login(self, username, password):
        pw_hash = self.hash_password(password)
        self.cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, pw_hash))
        return self.cursor.fetchone() is not None

    def register_user(self, username, password):
        pw_hash = self.hash_password(password)
        self.cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, pw_hash))
        self.conn.commit()


# ==========================================
# PART 2: LOGIN & REGISTRATION GUI
# ==========================================
class LoginWindow:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title("EMS - Login")
        self.root.geometry("380x320")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f4f8")

        tk.Label(root, text="Employee Management System", font=("Segoe UI", 14, "bold"), bg="#f0f4f8", fg="#1e293b").pack(pady=(25, 5))
        tk.Label(root, text="DBMS Portal Login", font=("Segoe UI", 10), bg="#f0f4f8", fg="#64748b").pack(pady=(0, 20))

        frame = tk.Frame(root, bg="#f0f4f8")
        frame.pack(pady=5)

        tk.Label(frame, text="Username:", font=("Segoe UI", 10), bg="#f0f4f8").grid(row=0, column=0, sticky="w", pady=5)
        self.user_entry = ttk.Entry(frame, width=25, font=("Segoe UI", 10))
        self.user_entry.grid(row=0, column=1, padx=10, pady=5)
        self.user_entry.insert(0, "admin")

        tk.Label(frame, text="Password:", font=("Segoe UI", 10), bg="#f0f4f8").grid(row=1, column=0, sticky="w", pady=5)
        self.pass_entry = ttk.Entry(frame, width=25, show="*", font=("Segoe UI", 10))
        self.pass_entry.grid(row=1, column=1, padx=10, pady=5)
        self.pass_entry.insert(0, "admin123")

        btn_frame = tk.Frame(root, bg="#f0f4f8")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Login", width=12, bg="#2563eb", fg="white", font=("Segoe UI", 10, "bold"), command=self.login).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Register User", width=12, bg="#475569", fg="white", font=("Segoe UI", 10), command=self.register).grid(row=0, column=1, padx=5)

    def login(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()
        if self.db.verify_login(username, password):
            self.root.destroy()
            main_root = tk.Tk()
            MainDashboard(main_root, self.db, username)
            main_root.mainloop()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def register(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not username or not password:
            messagebox.showwarning("Input Error", "Enter both username and password to register.")
            return
        try:
            self.db.register_user(username, password)
            messagebox.showinfo("Success", f"User '{username}' registered! You can now log in.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists.")


# ==========================================
# PART 3: MAIN DASHBOARD & CRUD OPERATIONS
# ==========================================
class MainDashboard:
    def __init__(self, root, db, logged_user):
        self.root = root
        self.db = db
        self.root.title(f"Employee Management System - Logged in as {logged_user}")
        self.root.geometry("950x560")
        self.root.configure(bg="#f8fafc")

        # Top Header
        header = tk.Frame(root, bg="#1e293b", height=50)
        header.pack(fill="x")
        tk.Label(header, text="EMPLOYEE MANAGEMENT SYSTEM (DBMS)", font=("Segoe UI", 13, "bold"), bg="#1e293b", fg="white").pack(side="left", padx=20, pady=10)
        tk.Button(header, text="Logout", bg="#dc2626", fg="white", font=("Segoe UI", 9, "bold"), command=self.logout).pack(side="right", padx=20, pady=10)

        # Input Form
        form_frame = tk.LabelFrame(root, text="Employee Details", font=("Segoe UI", 10, "bold"), bg="#f8fafc", padx=15, pady=10)
        form_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(form_frame, text="Full Name:", bg="#f8fafc").grid(row=0, column=0, sticky="w", pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var, width=25).grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Email:", bg="#f8fafc").grid(row=0, column=2, sticky="w", pady=5)
        self.email_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.email_var, width=25).grid(row=0, column=3, padx=10, pady=5)

        tk.Label(form_frame, text="Job Title:", bg="#f8fafc").grid(row=1, column=0, sticky="w", pady=5)
        self.title_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.title_var, width=25).grid(row=1, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Salary:", bg="#f8fafc").grid(row=1, column=2, sticky="w", pady=5)
        self.salary_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.salary_var, width=25).grid(row=1, column=3, padx=10, pady=5)

        tk.Label(form_frame, text="Hire Date (YYYY-MM-DD):", bg="#f8fafc").grid(row=2, column=0, sticky="w", pady=5)
        self.date_var = tk.StringVar(value="2026-12-01")
        ttk.Entry(form_frame, textvariable=self.date_var, width=25).grid(row=2, column=1, padx=10, pady=5)

        tk.Label(form_frame, text="Department:", bg="#f8fafc").grid(row=2, column=2, sticky="w", pady=5)
        self.dept_var = tk.StringVar()
        self.dept_combo = ttk.Combobox(form_frame, textvariable=self.dept_var, width=22, state="readonly")
        self.dept_combo.grid(row=2, column=3, padx=10, pady=5)
        self.load_departments()

        # Action Buttons
        btn_frame = tk.Frame(root, bg="#f8fafc")
        btn_frame.pack(fill="x", padx=20, pady=5)

        tk.Button(btn_frame, text="Add Employee", width=15, bg="#16a34a", fg="white", font=("Segoe UI", 9, "bold"), command=self.add_employee).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update Selected", width=15, bg="#2563eb", fg="white", font=("Segoe UI", 9, "bold"), command=self.update_employee).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete Selected", width=15, bg="#dc2626", fg="white", font=("Segoe UI", 9, "bold"), command=self.delete_employee).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear Fields", width=12, bg="#64748b", fg="white", font=("Segoe UI", 9), command=self.clear_fields).pack(side="left", padx=5)
        tk.Button(btn_frame, text="View ER Diagram", width=15, bg="#7c3aed", fg="white", font=("Segoe UI", 9, "bold"), command=lambda: show_er_diagram(self.root)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="View Normalization", width=16, bg="#d97706", fg="white", font=("Segoe UI", 9, "bold"), command=lambda: show_normalization(self.root)).pack(side="left", padx=5)
        # Data Table
        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("ID", "Name", "Email", "Job Title", "Salary", "Hire Date", "Department")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)
        self.load_employees()

    def load_departments(self):
        self.db.cursor.execute("SELECT dept_id, dept_name FROM departments")
        self.dept_map = {f"{name} (ID:{did})": did for did, name in self.db.cursor.fetchall()}
        self.dept_combo["values"] = list(self.dept_map.keys())
        if self.dept_combo["values"]:
            self.dept_combo.current(0)

    def load_employees(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.db.cursor.execute("""
            SELECT e.emp_id, e.full_name, e.email, e.job_title, e.salary, e.hire_date, d.dept_name
            FROM employees e
            LEFT JOIN departments d ON e.dept_id = d.dept_id
        """)
        for row in self.db.cursor.fetchall():
            self.tree.insert("", "end", values=row)

    def add_employee(self):
        try:
            dept_id = self.dept_map.get(self.dept_var.get())
            self.db.cursor.execute("""
                INSERT INTO employees (full_name, email, job_title, salary, hire_date, dept_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (self.name_var.get(), self.email_var.get(), self.title_var.get(), float(self.salary_var.get()), self.date_var.get(), dept_id))
            self.db.conn.commit()
            self.load_employees()
            self.clear_fields()
            messagebox.showinfo("Success", "Employee added successfully.")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def on_row_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        self.selected_emp_id = values[0]
        self.name_var.set(values[1])
        self.email_var.set(values[2])
        self.title_var.set(values[3])
        self.salary_var.set(values[4])
        self.date_var.set(values[5])

    def update_employee(self):
        if not hasattr(self, "selected_emp_id"):
            messagebox.showwarning("Selection Error", "Select an employee row from the table first.")
            return
        try:
            dept_id = self.dept_map.get(self.dept_var.get())
            self.db.cursor.execute("""
                UPDATE employees SET full_name=?, email=?, job_title=?, salary=?, hire_date=?, dept_id=?
                WHERE emp_id=?
            """, (self.name_var.get(), self.email_var.get(), self.title_var.get(), float(self.salary_var.get()), self.date_var.get(), dept_id, self.selected_emp_id))
            self.db.conn.commit()
            self.load_employees()
            messagebox.showinfo("Updated", "Employee record updated.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_employee(self):
        if not hasattr(self, "selected_emp_id"):
            messagebox.showwarning("Selection Error", "Select an employee row from the table first.")
            return
        self.db.cursor.execute("DELETE FROM employees WHERE emp_id=?", (self.selected_emp_id,))
        self.db.conn.commit()
        self.load_employees()
        self.clear_fields()
        messagebox.showinfo("Deleted", "Employee record deleted.")

    def clear_fields(self):
        self.name_var.set("")
        self.email_var.set("")
        self.title_var.set("")
        self.salary_var.set("")
        if hasattr(self, "selected_emp_id"):
            del self.selected_emp_id

    def logout(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginWindow(login_root, self.db)
        login_root.mainloop()

if __name__ == "__main__":
    db = Database()
    root = tk.Tk()
    LoginWindow(root, db)
    root.mainloop()