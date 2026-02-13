from odoo import models, fields, api # type: ignore
from datetime import timedelta
from odoo.exceptions import ValidationError # type: ignore

class PerruqueriaCita(models.Model):
    _name = 'perruqueria.cita'
    _description = 'Cita de Perruqueria'

    #--- Estat de la cita ---#
    estat = fields.Selection(
        [
            ('draft', 'Borrador'),
            ('confirmed', 'Confirmada'),
            ('done', 'Realitzada'),
            ('cancelled', 'Cancel·lada'),
        ],
        string='Estat',
        default='draft',
        tracking=True,
    )

    # Guardar possibles canvis sobre les dades, sense modificar l'estat
    def action_save(self):
        return True

    # Per a confirmar una cita (borrador -> confirmada)
    def action_confirm(self):
        for cita in self:
            if cita.estat != 'draft':
                raise ValidationError("Només pots confirmar cites en estat borrador.")
            
            # Validar solapament abans de confirmar
            overlap = self.search([
                ('id', '!=', cita.id),
                ('client_id', '=', cita.client_id.id),
                ('estat', 'in', ['confirmed', 'done']),
                ('data', '<', cita.hora_fi),
                ('hora_fi', '>', cita.data),
            ])
            if overlap:
                raise ValidationError("No pots confirmar la cita perquè es solapa amb una altra.")

            cita.estat = 'confirmed'
    
    # Per a una cita que ja s'ha fet (confirmada -> realitzada)
    def action_done(self):
        for cita in self:
            if cita.estat != 'confirmed':
                raise ValidationError("Només pots realitzar cites confirmades.")
            cita.estat = 'done'
            cita._update_client_vip_status()

    # Per a una cita que al final no s'ha fet (confirmada -> candel·lada)
    def action_cancel(self):
        for cita in self:
            if cita.estat != 'confirmed':
                raise ValidationError("Només pots cancel·lar cites confirmades.")
            cita.estat = 'cancelled'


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

    def _get_or_create_vip_category(self):
        cat = self.env["res.partner.category"]

        # Buscar si ja existix una etiqueta amb este nom
        vip = cat.search([("name", "=", "VIP 💇🏻‍♀️⭐")], limit=1)

        # Si no existix → crear-la
        if not vip:
            vip = cat.create({ "name": "VIP 💇🏻‍♀️⭐",})

        return vip
    
    def _update_client_vip_status(self):
        vip_tag = self._get_or_create_vip_category()

        for cita in self:
            if not cita.client_id:
                continue

            # Comptar cites REALITZADES del client
            done_count = self.search_count([
                ("client_id", "=", cita.client_id.id),
                ("estat", "=", "done"),
            ])

            # Assignar o llevar etiqueta
            if done_count > 4:
                cita.client_id.category_id |= vip_tag
            else:
                cita.client_id.category_id -= vip_tag

    es_client_vip = fields.Boolean(
        string="És client VIP",
        compute="_compute_es_client_vip",
        store=False
    )

    @api.depends('client_id.category_id')
    def _compute_es_client_vip(self):
        for record in self:
            record.es_client_vip = any(
                cat.name == "VIP 💇🏻‍♀️⭐"
                for cat in record.client_id.category_id
            )

    #--- Estilista ---#
    estilista_id = fields.Many2one(
        'hr.employee',
        string='Estilista',
        domain=[('name', '!=', 'Administrator')],
        required=True
    )
    
    #--- Titol i color (en la vista del calendari) ---#
    _rec_name = 'title'

    title = fields.Char(
        string="Títol", 
        compute="_compute_title", 
        store=True
    )

    @api.depends('client_id', 'estilista_id', 'estat')
    def _compute_title(self):
        for cita in self:
            # Icones segons estat
            icones = {
                'draft': '📝',
                'confirmed': '📅✔️',
                'done': '✅',
                'cancelled': '❌',
            }

            icona = icones.get(cita.estat, '')
            es_vip = any(cat.name == "VIP 💇🏻‍♀️⭐" for cat in cita.client_id.category_id)

            # Construcció del títol
            if cita.client_id and cita.estilista_id:
                vip_txt = " ⭐" if es_vip else ""
                cita.title = f"{icona} {cita.client_id.name}{vip_txt}, {cita.estilista_id.name}"
            else:
                cita.title = f"{icona} Cita"
    
    color_estilista = fields.Integer(
        string="Color", 
        compute="_compute_color", 
        store=True
    )

    @api.depends('estilista_id')
    def _compute_color(self):
        for cita in self:
            cita.color_estilista = cita.estilista_id.id % 12 if cita.estilista_id else 0


    #--- Data i hora d'inici ---#
    data = fields.Datetime(
        string='Data i hora d\'inici',
        required=True
    )


    #--- Servicis de la cita ---#
    servicis_cita = fields.One2many(
        'perruqueria.cita.servici',
        'cita_id',
        string='Servicis',
        domain="[('id', 'not in', parent.servicis_cita.servici_id)]",
        required=True
    )

    #--- Duració total de la cita ---#
    duracio_total = fields.Integer(
        string='Duració total (minuts)',
        compute='_compute_duracio_total',
        store=True
    )

    @api.depends('servicis_cita.duracio')
    def _compute_duracio_total(self):
        for cita in self:
            cita.duracio_total = sum(cita.servicis_cita.mapped('duracio'))


    #--- Hora final de la cita ---#
    hora_fi = fields.Datetime(
        string='Hora de fi',
        compute='_compute_hora_fi',
        store=True
    )

    @api.depends('data', 'duracio_total')
    def _compute_hora_fi(self):
        for cita in self:
            cita.hora_fi = cita.data + timedelta(minutes=cita.duracio_total) if cita.data and cita.duracio_total else False

    #--- Preu total pels servicis aplicats ---#
    preu_total = fields.Float(
        string='Preu total (€)',
        compute='_compute_preu_total',
        store=True
    )

    @api.depends('servicis_cita.preu')
    def _compute_preu_total(self):
        for cita in self:
            cita.preu_total = sum(cita.servicis_cita.mapped('preu'))
    
    #--- VALIDACIONS ---#

    # Ha de tindre almenys un servici
    @api.constrains('servicis_cita')
    def _check_servicis(self):
        for cita in self:
            if not cita.servicis_cita:
                raise ValidationError("Has de seleccionar almenys un servici.")


    # El client no pot tindre cites solapades
    @api.constrains('client_id', 'data', 'hora_fi', 'estat')
    def _check_client_overlap(self):
        for cita in self:
            # Si està en borrador o cancel·lada → no validar solapament
            if cita.estat in ('draft', 'cancelled'):
                continue

            if not cita.data or not cita.hora_fi:
                continue

            overlap = self.search([
                ('id', '!=', cita.id),
                ('client_id', '=', cita.client_id.id),
                ('estat', 'in', ['confirmed', 'done']),
                ('data', '<', cita.hora_fi),
                ('hora_fi', '>', cita.data),
            ])

            if overlap:
                raise ValidationError("El client ja té una cita que es solapa amb aquesta.")

    # L'estilista no pot tindre cites solapades
    @api.constrains('estilista_id', 'data', 'hora_fi', 'estat')
    def _check_estilista_overlap(self):
        for cita in self:
            if cita.estat in ('draft', 'cancelled'):
                continue

            if not cita.data or not cita.hora_fi:
                continue

            overlap = self.search([
                ('id', '!=', cita.id),
                ('estilista_id', '=', cita.estilista_id.id),
                ('estat', 'in', ['confirmed', 'done']),
                ('data', '<', cita.hora_fi),
                ('hora_fi', '>', cita.data),
            ])

            if overlap:
                raise ValidationError("L'estilista ja té una cita que es solapa amb aquesta.")

    def create(self, vals):
        rec = super().create(vals)
        rec._update_client_vip_status()
        return rec

    def write(self, vals):
        for cita in self:
            # Si està finalitzada o cancel·lada, no es pot editar res
            if cita.estat in ('done', 'cancelled'):
                # PERÒ: si l'únic que s'està canviant és l'estat, sí que ho permetem
                if 'estat' in vals and len(vals) == 1:
                    res = super(PerruqueriaCita, self).write(vals)
                    self._update_client_vip_status()
                    return res
                
                raise ValidationError("No pots editar una cita realitzada o cancel·lada.")
        
        res = super(PerruqueriaCita, self).write(vals)
        self._update_client_vip_status()
        return res
    
    def unlink(self):
        # Guardem els clients afectats abans d'eliminar les cites
        clients = self.mapped('client_id')

        res = super(PerruqueriaCita, self).unlink()

        # Després d'eliminar, recalcularem el VIP de cada client afectat
        for client in clients:
            # Busquem totes les cites realitzades que queden
            done_count = self.search_count([
                ("client_id", "=", client.id),
                ("estat", "=", "done"),
            ])

            vip_tag = self._get_or_create_vip_category()

            if done_count > 5:
                client.category_id |= vip_tag
            else:
                client.category_id -= vip_tag

        return res
