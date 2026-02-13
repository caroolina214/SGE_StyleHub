from odoo import models,fields # type: ignore

class PerruqueriaCategoriaServici(models.Model):
    _name = 'perruqueria.categoria.servici'
    _description = 'Categoria d\'un servici'

    name = fields.Char(
        string="Nom de la categoria", 
        required=True
    )

    _order = "name asc"

    _sql_constraints = [(
        'unique_categoria_name', 
        'unique(name)',
        'Ja existeix una categoria amb aquest nom.'
    )]