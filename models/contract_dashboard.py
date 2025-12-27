from odoo import models, fields, api
from datetime import datetime, timedelta

class ContractDashboard(models.Model):
    _name = 'contract.dashboard'
    _description = 'Contract Dashboard'
    _auto = False  # Tidak buat tabel di database
    
    date = fields.Date(string='Date')
    contract_count = fields.Integer(string='Contract Count')
    period_type = fields.Selection([
        ('day', 'Daily'),
        ('week', 'Weekly'),
        ('month', 'Monthly')
    ], string='Period Type')
    
    def init(self):
        """Create SQL view for dashboard data"""
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW contract_dashboard AS (
                SELECT
                    ROW_NUMBER() OVER (ORDER BY DATE(create_date)) as id,
                    DATE(create_date) as date,
                    COUNT(*) as contract_count,
                    'day' as period_type
                FROM od_contract
                GROUP BY DATE(create_date)
            )
        """)


class ContractDashboardTransient(models.TransientModel):
    _name = 'contract.dashboard.transient'
    _description = 'Contract Dashboard Transient'
    
    period = fields.Selection([
        ('day', 'Last 30 Days'),
        ('week', 'Last 12 Weeks'),
        ('month', 'Last 12 Months')
    ], string='Period', default='day', required=True)
    
    # Statistics fields
    today_count = fields.Integer(string='Today', compute='_compute_statistics')
    this_week_count = fields.Integer(string='This Week', compute='_compute_statistics')
    this_month_count = fields.Integer(string='This Month', compute='_compute_statistics')
    total_count = fields.Integer(string='Total Contracts', compute='_compute_statistics')
    
    @api.depends('period')
    def _compute_statistics(self):
        for record in self:
            today = fields.Date.today()
            
            # Today
            record.today_count = self.env['od.contract'].search_count([
                ('create_date', '>=', datetime.combine(today, datetime.min.time())),
                ('create_date', '<=', datetime.combine(today, datetime.max.time()))
            ])
            
            # This Week
            week_start = today - timedelta(days=today.weekday())
            record.this_week_count = self.env['od.contract'].search_count([
                ('create_date', '>=', datetime.combine(week_start, datetime.min.time()))
            ])
            
            # This Month
            month_start = today.replace(day=1)
            record.this_month_count = self.env['od.contract'].search_count([
                ('create_date', '>=', datetime.combine(month_start, datetime.min.time()))
            ])
            
            # Total
            record.total_count = self.env['od.contract'].search_count([])
    
    def action_view_daily_chart(self):
        """View daily contracts in graph"""
        today = fields.Date.today()
        date_from = today - timedelta(days=29)
        
        return {
            'name': 'Daily Contracts (Last 30 Days)',
            'type': 'ir.actions.act_window',
            'res_model': 'od.contract',
            'view_mode': 'graph,pivot,list',
            'domain': [
                ('create_date', '>=', datetime.combine(date_from, datetime.min.time())),
                ('create_date', '<=', datetime.combine(today, datetime.max.time()))
            ],
            'context': {
                'graph_measure': '__count__',
                'group_by': ['create_date:day'],
            }
        }

    def action_view_weekly_chart(self):
        """View weekly contracts in graph"""
        today = fields.Date.today()
        date_from = today - timedelta(weeks=12)
        
        return {
            'name': 'Weekly Contracts (Last 12 Weeks)',
            'type': 'ir.actions.act_window',
            'res_model': 'od.contract',
            'view_mode': 'graph,pivot,list',
            'domain': [
                ('create_date', '>=', datetime.combine(date_from, datetime.min.time())),
                ('create_date', '<=', datetime.combine(today, datetime.max.time()))
            ],
            'context': {
                'graph_measure': '__count__',
                'group_by': ['create_date:week'],
            }
        }

    def action_view_monthly_chart(self):
        """View monthly contracts in graph"""
        today = fields.Date.today()
        date_from = today - timedelta(days=365)
        
        return {
            'name': 'Monthly Contracts (Last 12 Months)',
            'type': 'ir.actions.act_window',
            'res_model': 'od.contract',
            'view_mode': 'graph,pivot,list',
            'domain': [
                ('create_date', '>=', datetime.combine(date_from, datetime.min.time())),
                ('create_date', '<=', datetime.combine(today, datetime.max.time()))
            ],
            'context': {
                'graph_measure': '__count__',
                'group_by': ['create_date:month'],
            }
        }

    def action_view_contracts(self):
        """View all contracts"""
        return {
            'name': 'Contracts',
            'type': 'ir.actions.act_window',
            'res_model': 'od.contract',
            'view_mode': 'list,form,kanban',
        }
    
    def action_refresh(self):
        """Refresh dashboard"""
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }