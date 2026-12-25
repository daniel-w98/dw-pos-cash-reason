from odoo import api, models
from odoo.exceptions import UserError


class PosSession(models.Model):
    _inherit = 'pos.session'

    @api.model
    def _load_pos_data_models(self, config):
        """Send the cash reasons to the till."""
        return super()._load_pos_data_models(config) + ['dnw.pos.cash.reason']

    def filter_local_data(self, models_to_filter):
        """Let the till also forget the reasons that no longer belong to this shop."""
        result = super().filter_local_data(models_to_filter)
        Reason = self.env['dnw.pos.cash.reason']
        ids = [int(reason_id) for reason_id in models_to_filter.get(Reason._name, [])]
        if ids:
            allowed = Reason.search(Reason._load_pos_data_domain({'pos.config': self.config_id}))
            result[Reason._name] = list(set(ids) - set(allowed.ids))
        return result

    def try_cash_in_out(self, _type, amount, reason, partner_id, **kwargs):
        """Book a cash move to the account of its reason.

        The till sends the reason in the context, because other modules do not pass on
        extra arguments. A move recorded offline arrives later. An invalid reason must not
        raise, because that would block the queue of the till: the money then goes to the
        suspense account as in standard Odoo.
        """
        sent = self.env.context.get('dnw_cash_reason') or {}
        picked = self.env['dnw.pos.cash.reason']
        if sent.get('id'):
            # The till does not allow this, so it cannot come from its queue.
            if self.currency_id.compare_amounts(amount, 0) <= 0:
                raise UserError(self.env._("The amount must be more than zero."))
            picked = picked.sudo().browse(sent['id']).exists()
            reason = ': '.join(part for part in (picked.name or sent.get('name'), reason) if part)
        self = self.with_context(dnw_cash_move={  # noqa: PLW0642
            'type': _type,
            'reason_id': picked.id if picked.company_id == self.company_id else False,
        })
        return super().try_cash_in_out(_type, amount, reason, partner_id, **kwargs)
