{
    "name": "OD Rental Management",
    "version": "1.0.0",
    "summary": "Vehicle Rental Management System",
    "description": """
        Complete Rental Management System
        ==================================
        Features:
        * Vehicle Management with states (Available, Unavailable, Maintenance)
        * Contract Management with customer and driver
        * Document storage for contracts
        * Reports with date filtering
        * Dashboard with statistics
        * Smart buttons for contracts and driver history
    """,
    "category": "Operations/Rental",
    "author": "Mochammad Nadhiful Alim",
    "license": "LGPL-3",
    "depends": [
        "base",
        "hr",
        "mail"
    ],
    "data": [
        "views/od_rental_menu.xml",      # ← Tambahkan ini PERTAMA
        "views/vehicle_view.xml",
        "views/contract_view.xml",
        "views/contract_report_wizard_view.xml",  # Tambahkan
        "reports/contract_report_template.xml", 
        "views/contract_dashboard_view.xml",  # Tambahkan
        "security/ir.model.access.csv",        
    ],
    "assets": {
        "web.assets_backend": [
            # Load Chart.js dari CDN
            "https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js",
            # Custom files
            "od_rental_management/static/src/js/contract_dashboard.js",
            "od_rental_management/static/src/xml/contract_dashboard.xml",
        ],
    },
    "installable": True,
    "application": True,
}
