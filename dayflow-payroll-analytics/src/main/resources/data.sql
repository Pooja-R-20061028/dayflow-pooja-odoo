-- ============================================================
-- Demo seed data for Payroll + Analytics + UI module
-- Login: admin@dayflow.com / admin123  (ADMIN)
--        anitha@dayflow.com / emp123   (EMPLOYEE)
--        ravi@dayflow.com   / emp123   (EMPLOYEE)
-- ============================================================

INSERT IGNORE INTO employees (id, employee_code, full_name, email, department, designation, joining_date, role) VALUES
(1, 'EMP1001', 'Admin User',   'admin@dayflow.com',  'HR',          'HR Manager',        '2022-01-10', 'ADMIN'),
(2, 'EMP1002', 'Anitha Kumar', 'anitha@dayflow.com', 'Engineering', 'Software Engineer',  '2023-06-01', 'EMPLOYEE'),
(3, 'EMP1003', 'Ravi Shankar', 'ravi@dayflow.com',   'Engineering', 'QA Engineer',        '2023-08-15', 'EMPLOYEE'),
(4, 'EMP1004', 'Priya Menon',  'priya@dayflow.com',  'Marketing',   'Marketing Executive','2024-01-20', 'EMPLOYEE'),
(5, 'EMP1005', 'Kiran Das',    'kiran@dayflow.com',  'Sales',       'Sales Associate',    '2024-03-05', 'EMPLOYEE');

INSERT IGNORE INTO app_users (id, username, password, role, employee_id) VALUES
(1, 'admin@dayflow.com',  '$2b$10$zekFAJhiLQqML/r/hKptV.rC5ccpGw5om09spRQoIxTShh3fLwyA2', 'ADMIN',    1),
(2, 'anitha@dayflow.com', '$2b$10$tDFg7UiFi060JlxXIM4.b.KfUJs/5YIveDLHYNQgYiQ11t6XFnUN.', 'EMPLOYEE', 2),
(3, 'ravi@dayflow.com',   '$2b$10$tDFg7UiFi060JlxXIM4.b.KfUJs/5YIveDLHYNQgYiQ11t6XFnUN.', 'EMPLOYEE', 3),
(4, 'priya@dayflow.com',  '$2b$10$tDFg7UiFi060JlxXIM4.b.KfUJs/5YIveDLHYNQgYiQ11t6XFnUN.', 'EMPLOYEE', 4),
(5, 'kiran@dayflow.com',  '$2b$10$tDFg7UiFi060JlxXIM4.b.KfUJs/5YIveDLHYNQgYiQ11t6XFnUN.', 'EMPLOYEE', 5);

INSERT IGNORE INTO salary_structures (id, employee_id, basic, hra, allowances, deductions) VALUES
(1, 1, 45000, 15000, 5000, 3000),
(2, 2, 38000, 12000, 4000, 2500),
(3, 3, 32000, 10000, 3000, 2000),
(4, 4, 28000, 9000,  3000, 1800),
(5, 5, 26000, 8000,  2500, 1500);

-- A couple of prior months already run, so Payroll history & Analytics
-- payroll-cost trend have something to show immediately.
INSERT IGNORE INTO payslips (id, employee_id, month, year, basic, hra, allowances, deductions, net_pay, generated_on) VALUES
(1, 2, 6, 2026, 38000, 12000, 4000, 2500, 51500, '2026-06-28'),
(2, 2, 7, 2026, 38000, 12000, 4000, 2500, 51500, '2026-07-28'),
(3, 3, 6, 2026, 32000, 10000, 3000, 2000, 43000, '2026-06-28'),
(4, 3, 7, 2026, 32000, 10000, 3000, 2000, 43000, '2026-07-28'),
(5, 4, 7, 2026, 28000, 9000,  3000, 1800, 38200, '2026-07-28'),
(6, 5, 7, 2026, 26000, 8000,  2500, 1500, 35000, '2026-07-28');

-- Attendance: light sample across recent days for the analytics rate chart.
INSERT IGNORE INTO attendance_records (id, employee_id, date, status) VALUES
(1,  2, CURRENT_DATE - INTERVAL 1 DAY, 'PRESENT'),
(2,  2, CURRENT_DATE - INTERVAL 2 DAY, 'PRESENT'),
(3,  2, CURRENT_DATE - INTERVAL 3 DAY, 'LEAVE'),
(4,  3, CURRENT_DATE - INTERVAL 1 DAY, 'PRESENT'),
(5,  3, CURRENT_DATE - INTERVAL 2 DAY, 'ABSENT'),
(6,  3, CURRENT_DATE - INTERVAL 3 DAY, 'PRESENT'),
(7,  4, CURRENT_DATE - INTERVAL 1 DAY, 'PRESENT'),
(8,  4, CURRENT_DATE - INTERVAL 2 DAY, 'PRESENT'),
(9,  4, CURRENT_DATE - INTERVAL 3 DAY, 'HALF_DAY'),
(10, 5, CURRENT_DATE - INTERVAL 1 DAY, 'PRESENT'),
(11, 5, CURRENT_DATE - INTERVAL 2 DAY, 'PRESENT'),
(12, 5, CURRENT_DATE - INTERVAL 3 DAY, 'PRESENT');

INSERT IGNORE INTO leave_requests (id, employee_id, leave_type, start_date, end_date, status) VALUES
(1, 2, 'SICK',   CURRENT_DATE - INTERVAL 10 DAY, CURRENT_DATE - INTERVAL 9 DAY, 'APPROVED'),
(2, 3, 'PAID',   CURRENT_DATE - INTERVAL 20 DAY, CURRENT_DATE - INTERVAL 18 DAY, 'APPROVED'),
(3, 4, 'UNPAID', CURRENT_DATE - INTERVAL 5 DAY,  CURRENT_DATE - INTERVAL 5 DAY,  'REJECTED'),
(4, 5, 'PAID',   CURRENT_DATE - INTERVAL 2 DAY,  CURRENT_DATE + INTERVAL 1 DAY,  'PENDING');
