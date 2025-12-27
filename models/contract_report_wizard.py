from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ContractReportWizard(models.TransientModel):
    _name = 'contract.report.wizard'
    _description = 'Contract Report Wizard'

    date_from = fields.Date(
        string='Date From',
        required=True,
        default=fields.Date.context_today
    )
    
    date_to = fields.Date(
        string='Date To',
        required=True,
        default=fields.Date.context_today
    )

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for record in self:
            if record.date_to < record.date_from:
                raise ValidationError(
                    "Date To must be greater than or equal to Date From!"
                )

    def action_print_report(self):
        """Generate PDF report"""
        data = {
            'date_from': self.date_from,
            'date_to': self.date_to,
        }
        return self.env.ref('od_rental_management.action_report_contract').report_action(self, data=data)

    def action_view_report(self):
        """View report in tree/pivot"""
        self.ensure_one()
        
        # Ambil data contracts dalam rentang waktu
        contracts = self.env['od.contract'].search([
            ('start_date', '>=', self.date_from),
            ('start_date', '<=', self.date_to)
        ])
        
        return {
            'name': 'Contract Report',
            'type': 'ir.actions.act_window',
            'res_model': 'od.contract',
            'view_mode': 'tree,pivot,graph',
            'domain': [('id', 'in', contracts.ids)],
            'context': {
                'search_default_group_vehicle': 1,
                'search_default_group_driver': 1,
            }
        }