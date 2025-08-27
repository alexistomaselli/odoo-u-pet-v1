# -*- coding: utf-8 -*-
{
    'name': 'Custom Checkout Fields',
    'version': '18.0.1.0.0',
    'category': 'Website',
    'summary': 'Personalizar campos del formulario de checkout',
    'description': '''
        Módulo para personalizar los campos del formulario de checkout,
        específicamente para ocultar campos como "Nombre de la empresa" 
        y "Responsabilidad AFIP".
    ''',
    'author': 'Custom Development',
    'depends': ['website', 'website_sale'],
    'data': [
        'views/website_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'custom_checkout_fields/static/src/css/checkout_custom.css',
            'custom_checkout_fields/static/src/js/checkout_custom.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': False,
}