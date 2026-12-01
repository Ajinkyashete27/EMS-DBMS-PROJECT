USE ems_dbms;

-- Insert Users
INSERT INTO users (username, password_hash, role) VALUES
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Admin'),
('hr_manager', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'HR');

-- Insert Departments
INSERT INTO departments (dept_name, location) VALUES
('Engineering', 'Pune'),
('Human Resources', 'Mumbai'),
('Finance', 'Bengaluru'),
('Marketing', 'Hyderabad');

-- Insert Employees
INSERT INTO employees (full_name, email, job_title, salary, hire_date, dept_id) VALUES
('Aarav Sharma', 'aarav.sharma@company.com', 'Software Engineer', 85000.00, '2025-06-15', 1),
('Priya Deshmukh', 'priya.d@company.com', 'Senior Developer', 110000.00, '2024-03-10', 1),
('Rohan Kulkarni', 'rohan.k@company.com', 'HR Specialist', 62000.00, '2025-08-01', 2),
('Sneha Patil', 'sneha.patil@company.com', 'Financial Analyst', 78000.00, '2025-01-20', 3),
('Vikram Joshi', 'vikram.j@company.com', 'Marketing Lead', 72000.00, '2026-02-11', 4);