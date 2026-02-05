from odoo import models, fields, api
from datetime import datetime, timedelta
from odoo.exceptions import ValidationError

class PerruqueriaCita(models.Model):
    _name = 'perruqueria.cita'
    _description = 'Cita de Perruqueria'

    #--- Client ---#
    client_id = fields.Many2one(
        'res.partner',
        string='Client',
        domain=[
            ('employee_ids', '=', False),
            ('is_company', '=', False),
            ('name', 'not ilike', 'Simplified Invoice Partner'),
        ],
        required=True
    )

    #--- Estilista ---#
    estilista_id = fields.Many2one(
        'res.partner',
        string='Estilista',
        domain=[
            ('employee_ids', '!=', False),
            ('is_company', '=', False),
            ('name', '!=', 'Administrator'),
            ('name', 'not ilike', 'Simplified Invoice Partner'),
        ],
        required=True
    )
    

    #--- Data i hora d'inici ---#
    data = fields.Datetime(
        string='Data i hora d\'inici',
        required=True
    )


    #--- Servicis de la cita ---#
    servicis = fields.Many2many(
        'perruqueria.servici',
        string='Servicis',
        required=True
    )


    #--- Duració total de la cita ---#
    duracio_total = fields.Integer(
        string='Duració total (minuts)',
        compute='_compute_duracio_total',
        store=True
    )

    @api.depends('servicis')
    def _compute_duracio_total(self):
        for cita in self:
            cita.duracio_total = sum(cita.servicis.mapped('duracio'))


    #--- Hora final de la cita ---#
    hora_fi = fields.Datetime(
        string='Hora de fi',
        compute='_compute_hora_fi',
        store=True
    )

    @api.depends('data', 'duracio_total')
    def _compute_hora_fi(self):
        for cita in self:
            if cita.data and cita.duracio_total:
                cita.hora_fi = cita.data + timedelta(minutes=cita.duracio_total)
            else:
                cita.hora_fi = False

    #--- Preu total pels servicis aplicats ---#
    preu_total = fields.Float(
        string='Preu total (€)',
        compute='_compute_preu_total',
        store=True
    )

    @api.depends('servicis')
    def _compute_preu_total(self):
        for cita in self:
            cita.preu_total = sum(cita.servicis.mapped('preu'))

    
    #--- VALIDACIONS ---#

    # Ha de tindre almenys un servici
    @api.constrains('servicis')
    def _check_servicis(self):
        for cita in self:
            if not cita.servicis:
                raise ValidationError("Has de seleccionar almenys un servei.")
    
    # No pot afegir el mateix servici més d'una vegada
    # @api.constrains('servicis')
    # def _check_servicis_duplicats(self):
    #     for cita in self:
    #         if cita.servicis:
    #             ids = cita.servicis.ids
    #             if len(ids) != len(set(ids)):
    #                 raise ValidationError("No pots afegir el mateix servei més d'una vegada.")
    @api.constrains('servicis')
    def _check_servicis_duplicats(self):
        for cita in self:
            ids = cita.servicis.ids
            if len(ids) != len(set(ids)):
                raise ValidationError("No pots afegir el mateix servei més d'una vegada.")


    # El client no pot tindre cites solapades
    @api.constrains('client_id', 'data', 'hora_fi')
    def _check_client_overlap(self):
        for cita in self:
            if not cita.data or not cita.hora_fi:
                continue

            overlap = self.search([
                ('id', '!=', cita.id),
                ('client_id', '=', cita.client_id.id),
                ('data', '<', cita.hora_fi),
                ('hora_fi', '>', cita.data),
            ])

            if overlap:
                raise ValidationError("El client ja té una cita que es solapa amb aquesta.")

    # L'estilista no pot tindre cites solapades
    @api.constrains('estilista_id', 'data', 'hora_fi')
    def _check_estilista_overlap(self):
        for cita in self:
            if not cita.data or not cita.hora_fi:
                continue

            overlap = self.search([
                ('id', '!=', cita.id),
                ('estilista_id', '=', cita.estilista_id.id),
                ('data', '<', cita.hora_fi),
                ('hora_fi', '>', cita.data),
            ])

            if overlap:
                raise ValidationError("L'estilista ja té una cita que es solapa amb aquesta.")
