from odoo import models, fields, api

class OdVehicle(models.Model):
    _name = "od.vehicle"
    _description = "Rental Vehicle"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(string="Vehicle Name", required=True, tracking=True)
    license_plate = fields.Char(string="License Plate", required=True, tracking=True)

    state = fields.Selection([
        ("available", "Available"),
        ("unavailable", "Unavailable"),
        ("maintenance", "Under Maintenance"),
    ], default="available", tracking=True)

    active = fields.Boolean(default=True)

    contract_ids = fields.One2many(
        "od.contract",
        "vehicle_id",
        string="Contracts"
    )

    contract_count = fields.Integer(
        string="Contracts",
        compute="_compute_contract_count"
    )

    driver_ids = fields.Many2many(
        "hr.employee",
        compute="_compute_driver_ids",
        string="Drivers"
    )

    driver_count = fields.Integer(
        compute="_compute_driver_ids",
        string="Driver Count"
    )

    # -----------------------
    # COMPUTE METHODS
    # -----------------------
    def _compute_contract_count(self):
        for rec in self:
            rec.contract_count = len(rec.contract_ids)

    def _compute_driver_ids(self):
        for rec in self:
            drivers = rec.contract_ids.mapped("driver_id")
            rec.driver_ids = drivers
            rec.driver_count = len(drivers)

    # -----------------------
    # SMART BUTTON ACTIONS
    # -----------------------
    def action_view_contracts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Contracts",
            "res_model": "od.contract",
            "view_mode": "tree,form",
            "domain": [("vehicle_id", "=", self.id)],
        }

    def action_view_driver_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Driver History",
            "res_model": "hr.employee",
            "view_mode": "tree,form",
            "domain": [("id", "in", self.driver_ids.ids)],
        }
