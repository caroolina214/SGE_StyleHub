from odoo import models, fields, api # type: ignore
from odoo.exceptions import ValidationError # type: ignore

class PerruqueriaServici(models.Model):
    _name = 'perruqueria.servici'
    _description = 'Servici de Perruqueria'

    name = fields.Char(
        string='Nom del servici', 
        required=True
    )
    
    categoria_id = fields.Many2one(
        'perruqueria.categoria.servici',
        string="Categoria",
        required=True
    )

    preu = fields.Float(
        string='Preu (€)', 
        required=True
    )

    @api.constrains('preu')
    def _check_preu(self):
        for rec in self:
            if rec.preu < 0:
                raise ValidationError("El preu del servici no pot ser negatiu.")

    duracio = fields.Integer(string='Duració (minuts)', required=True)
    @api.constrains('duracio')
    def _check_duracio(self):
        for rec in self:
            if rec.duracio <= 0:
                raise ValidationError("La duració del servici ha de ser major que zero.")
    
    _sql_constraints = [(
        'unique_nom_servici',
        'unique(name)',
        'Ja existeix un servici amb aquest nom.'
    )]
