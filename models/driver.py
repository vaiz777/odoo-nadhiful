from odoo import models, fields

class OdDriver(models.Model):
    _inherit = "hr.employee"

    is_driver = fields.Boolean(string="Is Driver")
    
    contract_ids = fields.One2many(
        "od.contract",
        "driver_id",
        string="Rental Contracts"
    )
