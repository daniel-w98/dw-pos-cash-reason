from odoo import fields, models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    dnw_allow_free_reason = fields.Boolean(
        string="Allow Cash Moves Without Reason", default=True)
