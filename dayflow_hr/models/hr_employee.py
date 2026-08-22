from odoo import models, fields, api


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    employee_code = fields.Char(string='Employee ID', copy=False)
    dayflow_role = fields.Selection([
        ('employee', 'Employee'),
        ('hr_officer', 'HR / Admin'),
    ], string='Dayflow Role', default='employee', required=True)

    today_attendance_status = fields.Selection([
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('half_day', 'Half-day'),
        ('leave', 'Leave'),
    ], string='Today Status', compute='_compute_today_attendance_status')

    leave_request_count = fields.Integer(
        string='Leave Requests', compute='_compute_leave_request_count')

    @api.depends('attendance_state')
    def _compute_today_attendance_status(self):
        for emp in self:
            today = fields.Date.context_today(emp)
            leave = self.env['hr.leave'].search([
                ('employee_id', '=', emp.id),
                ('state', '=', 'validate'),
                ('date_from', '<=', today),
                ('date_to', '>=', today),
            ], limit=1)
            if leave:
                emp.today_attendance_status = 'leave'
            elif emp.attendance_state == 'checked_in':
                emp.today_attendance_status = 'present'
            else:
                att = self.env['hr.attendance'].search([
                    ('employee_id', '=', emp.id),
                    ('check_in', '>=', today),
                ], limit=1)
                emp.today_attendance_status = 'present' if att else 'absent'

    def _compute_leave_request_count(self):
        for emp in self:
            emp.leave_request_count = self.env['hr.leave'].search_count(
                [('employee_id', '=', emp.id)])

    def action_view_leave_requests(self):
        self.ensure_one()
        return {
            'name': 'Leave Requests',
            'type': 'ir.actions.act_window',
            'res_model': 'hr.leave',
            'view_mode': 'list,form',
            'domain': [('employee_id', '=', self.id)],
        }
