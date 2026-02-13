{
    'name': 'Perruqueria',
    'version': '1.0',
    'summary': 'Gestió de servicis de perruqueria',
    'author': 'Carolina Agulló Martínez',
    'category': 'Services',
    'depends': ['base','contacts', 'hr'],
    'data': [
        'security/ir.model.access.csv',
        'views/perruqueria_categoria_servici_views.xml',
        'views/perruqueria_servici_views.xml',
        'views/perruqueria_cita_views.xml',
        'views/perruqueria_view.xml',
    ],
    'images': [
        'static/description/icon.png'
    ],
    'installable': True,
    'application': True,
}