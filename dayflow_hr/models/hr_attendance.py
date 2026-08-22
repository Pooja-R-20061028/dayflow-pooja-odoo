from odoo import models, fields, api
from odoo.exceptions import ValidationError


class HrAttendance(models.Model):
    _inherit = 'hr.attendance'

    attendance_status = fields.Selection([
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('half_day', 'Half-day'),
        ('leave', 'Leave'),
    ], string='Status', default='present', compute='_compute_attendance_status', store=True)

    remarks = fields.Char(string='Remarks')

    @api.depends('check_in', 'check_out', 'worked_hours')
    def _compute_attendance_status(self):
        for rec in self:
            if rec.worked_hours and rec.worked_hours < 4:
                rec.attendance_status = 'half_day'
            else:
                rec.attendance_status = 'present'

    @api.constrains('check_in', 'check_out')
    def _check_validity(self):
        for rec in self:
            if rec.check_out and rec.check_in and rec.check_out < rec.check_in:
                raise ValidationError('Check-out time cannot be before check-in time.')
