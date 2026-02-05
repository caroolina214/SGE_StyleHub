{
    'name': 'Perruqueria',
    'version': '1.0',
    'summary': 'Gestió de serveis de perruqueria',
    'author': 'Carolina Agulló Martínez',
    'category': 'Services',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/perruqueria_view.xml',
        'views/perruqueria_servici_views.xml',
        'views/perruqueria_cita_views.xml',
    ],
    'images': [
        'static/description/icon.png'
    ],
    'installable': True,
    'application': True,
}