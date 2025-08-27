{
    'name': 'QR Management - AFPets',
    'version': '18.0.1.0.0',
    'category': 'Sales',
    'summary': 'Gestión de códigos QR para AFPets U-Pets',
    'description': """
        Módulo para la gestión integral de códigos QR en AFPets.
        
        Funcionalidades:
        - Creación de lotes de códigos QR
        - Asignación de apoderados (vendedores)
        - Control de estado (activo/inactivo/vendido)
        - Asociación con clientes
        - Reportes de ventas y activación
        - Integración con sistema de membresías
    """,
    'author': 'AFPets',
    'website': 'https://afpets.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'sale',
        'stock',
        'contacts',
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/qr_security.xml',
        'data/qr_sequence.xml',
        'views/qr_batch_views.xml',
        'views/qr_code_views.xml',
        'views/qr_agent_views.xml',
        'views/qr_menu.xml',
        'reports/qr_batch_report.xml',
        'wizards/qr_batch_wizard_views.xml',
    ],
    'demo': [
        'demo/qr_demo.xml',
    ],
    'images': ['static/description/icon.png'],
    'installable': True,
    'auto_install': False,
    'application': True,
}