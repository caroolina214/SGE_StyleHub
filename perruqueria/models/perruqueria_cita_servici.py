from odoo import models, fields, api # type: ignore
from odoo.exceptions import ValidationError # type: ignore

class PerruqueriaCitaServici(models.Model):
    _name = 'perruqueria.cita.servici'
    _description = 'Servici a realtzar en una cita concreta'
    _rec_name = 'servici_id'

    # Relació amb la cita
    cita_id = fields.Many2one(
        'perruqueria.cita',
        string="Cita",
        required=True,
        ondelete='cascade'
    )

    # Servici seleccionat
    servici_id = fields.Many2one(
        'perruqueria.servici',
        string="Servici",
        required=True
    )

    # Preu personalitzat per a esta cita
    preu = fields.Float(
        string="Preu",
        required=True
    )

    # Duració personalitzada per a esta cita
    duracio = fields.Integer(
        string="Duració (minuts)",
        required=True
    )

    @api.onchange('servici_id')
    def _onchange_servici_id(self):
        # Copiem preu i duració del servici original
        if self.servici_id:
            self.preu = self.servici_id.preu
            self.duracio = self.servici_id.duracio
    
    @api.constrains('preu')
    def _check_preu(self):
        for rec in self:
            if rec.preu < 0:
                raise ValidationError("El preu del servici en la cita no pot ser negatiu.")

    @api.constrains('duracio')
    def _check_duracio(self):
        for rec in self:
            if rec.duracio <= 0:
                raise ValidationError("La duració del servici en la cita ha de ser major que zero.")
    
    _sql_constraints = [(
        'unique_servici_per_cita',
        'unique(cita_id, servici_id)',
        'No pots afegir el mateix servici més d’una vegada en una cita.'
    )]
