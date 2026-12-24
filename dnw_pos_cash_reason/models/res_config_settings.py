from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    pos_dnw_allow_free_reason = fields.Boolean(
        related='pos_config_id.dnw_allow_free_reason', readonly=False)
