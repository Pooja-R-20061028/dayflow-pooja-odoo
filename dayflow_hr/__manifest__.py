{
    'name': 'Dayflow HR Operations',
    'version': '17.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Attendance, Leave and HR Operations module for Dayflow HRMS',
    'description': """
Dayflow HR Operations
======================
Covers:
- Employee check-in/check-out attendance tracking
- Daily/weekly attendance status (Present, Absent, Half-day, Leave)
- Leave / Time-off application and approval workflow
- HR/Admin dashboard actions for attendance and leave approvals
    """,
    'author': 'Dayflow Team',
    'depends': ['base', 'hr', 'hr_attendance', 'hr_holidays'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/leave_type_data.xml',
        'views/hr_employee_views.xml',
        'views/hr_attendance_views.xml',
        'views/hr_leave_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
