from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date

class OdContract(models.Model):
    _name = "od.contract"
    _description = "Rental Contract"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Contract Number", required=True, tracking=True)

    vehicle_id = fields.Many2one(
        "od.vehicle",
        string="Vehicle",
        required=True,
        tracking=True
    )

    driver_id = fields.Many2one(
        "hr.employee",
        string="Driver",
        domain="[('is_driver', '=', True)]",
        tracking=True
    )

    # Inherit customer dari res.partner
    customer_id = fields.Many2one(
        "res.partner",
        string="Customer",
        required=True,
        tracking=True
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )

    start_date = fields.Date(string="Pick-up Date", required=True, tracking=True)
    end_date = fields.Date(string="Drop-off Date", tracking=True)
    price = fields.Float(string="Rental Price", tracking=True)

    # Document storage - One2many untuk menyimpan attachments
    document_ids = fields.One2many(
        "od.contract.document",
        "contract_id",
        string="Documents"
    )

    # State untuk tracking
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', string="Status", tracking=True)

    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        """Validasi tanggal pick-up dan drop-off"""
        for record in self:
            today = date.today()
            
            # Validasi: Pick-up date tidak boleh < today
            if record.start_date and record.start_date < today:
                raise ValidationError(
                    "Pick-up Date cannot be in the past! "
                    "Please select today or a future date."
                )
            
            # Validasi: Drop-off date harus > pick-up date
            if record.end_date and record.start_date:
                if record.end_date <= record.start_date:
                    raise ValidationError(
                        "Drop-off Date must be after Pick-up Date! "
                        "Please select a valid date range."
                    )


class OdContractDocument(models.Model):
    _name = "od.contract.document"
    _description = "Contract Documents"

    name = fields.Char(string="Document Name", required=True)
    
    contract_id = fields.Many2one(
        "od.contract",
        string="Contract",
        required=True,
        ondelete='cascade'
    )
    
    document_file = fields.Binary(
        string="File",
        required=True,
        attachment=True
    )
    
    file_name = fields.Char(string="File Name")
    
    document_type = fields.Selection([
        ('id_card', 'ID Card'),
        ('driving_license', 'Driving License'),
        ('contract', 'Contract'),
        ('insurance', 'Insurance'),
        ('photo', 'Photo'),
        ('other', 'Other')
    ], string="Document Type", default='other')
    
    upload_date = fields.Date(
        string="Upload Date",
        default=fields.Date.today
    )
    
    notes = fields.Text(string="Notes")