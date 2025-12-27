from odoo import models, api

class ContractReport(models.AbstractModel):
    _name = 'report.od_rental_management.report_contract_template'
    _description = 'Contract Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        date_from = data.get('date_from')
        date_to = data.get('date_to')
        
        # Query untuk mendapatkan data vehicle dan driver dengan contracts
        query = """
            SELECT 
                v.id as vehicle_id,
                v.name as vehicle_name,
                v.license_plate,
                e.id as driver_id,
                e.name as driver_name,
                COUNT(DISTINCT c.id) as contract_count
            FROM od_vehicle v
            LEFT JOIN od_contract c ON c.vehicle_id = v.id
            LEFT JOIN hr_employee e ON c.driver_id = e.id
            WHERE c.start_date >= %s AND c.start_date <= %s
            GROUP BY v.id, v.name, v.license_plate, e.id, e.name
            ORDER BY v.name, e.name
        """
        
        self.env.cr.execute(query, (date_from, date_to))
        vehicle_driver_data = self.env.cr.dictfetchall()
        
        # Group data by vehicle and driver
        report_data = []
        for row in vehicle_driver_data:
            vehicle_id = row['vehicle_id']
            driver_id = row['driver_id']
            
            # Get contracts for this vehicle-driver combination
            domain = [
                ('vehicle_id', '=', vehicle_id),
                ('start_date', '>=', date_from),
                ('start_date', '<=', date_to)
            ]
            
            if driver_id:
                domain.append(('driver_id', '=', driver_id))
            else:
                domain.append(('driver_id', '=', False))
            
            contracts = self.env['od.contract'].search(domain, order='start_date')
            
            report_data.append({
                'vehicle_name': row['vehicle_name'],
                'license_plate': row['license_plate'],
                'driver_name': row['driver_name'] or 'No Driver',
                'contracts': contracts,
            })
        
        return {
            'doc_ids': docids,
            'doc_model': 'contract.report.wizard',
            'docs': self.env['contract.report.wizard'].browse(docids),
            'date_from': date_from,
            'date_to': date_to,
            'report_data': report_data,
        }