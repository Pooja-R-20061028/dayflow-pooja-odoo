from odoo import models, fields, api


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    hr_comments = fields.Text(string='HR/Admin Comments')

    def action_approve_with_comment(self):
        for rec in self:
            rec.action_approve()
        return True

    def action_refuse_with_comment(self):
        for rec in self:
            rec.action_refuse()
        return True
