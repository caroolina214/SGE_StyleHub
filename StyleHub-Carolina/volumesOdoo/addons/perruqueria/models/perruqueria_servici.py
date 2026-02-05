from odoo import models, fields

class PerruqueriaServici(models.Model):
    _name = 'perruqueria.servici'
    _description = 'Servici de Perruqueria'

    name = fields.Char(string='Nom del servei', required=True)
    categoria = fields.Selection([
        ('estilisme', 'Estilisme'),
        ('coloracio', 'Coloració'),
        ('tractament', 'Tractament'),
    ], string='Categoria', required=True)
    duracio = fields.Integer(string='Duració (minuts)', required=True)
    preu = fields.Float(string='Preu (€)', required=True)