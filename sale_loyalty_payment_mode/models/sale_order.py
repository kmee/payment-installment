# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.osv import expression


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _filter_programs_by_payment_mode(self, programs):
        self.ensure_one()
        return programs.filtered(
            lambda program: program._is_payment_mode_allowed(self.payment_mode_id)
        )

    def _program_check_compute_points(self, programs):
        allowed = self._filter_programs_by_payment_mode(programs)
        res = super()._program_check_compute_points(allowed)
        for program in programs - allowed:
            res[program] = {
                "error": _("This program is not available for this payment mode.")
            }
        return res

    def _try_apply_code(self, code):
        self.ensure_one()
        domain = expression.AND(
            [
                self._get_trigger_domain(),
                [("mode", "=", "with_code"), ("code", "=", code)],
            ]
        )
        program = self.env["loyalty.rule"].search(domain).program_id
        if not program:
            program = self.env["loyalty.card"].search([("code", "=", code)]).program_id
        if program and not self._filter_programs_by_payment_mode(program):
            return {"error": _("This code is not valid for this payment mode.")}
        return super()._try_apply_code(code)

    def write(self, vals):
        res = super().write(vals)
        if "payment_mode_id" in vals and not self.env.context.get(
            "skip_payment_mode_rewards_refresh"
        ):
            self.filtered(
                lambda order: order.state in ("draft", "sent")
            )._refresh_rewards_for_payment_mode()
        return res

    def _refresh_rewards_for_payment_mode(self):
        """Drop the rewards that stopped being valid and apply the new ones.

        Same recomputation the "Update Promotions" button does, plus the
        automatic application of the rewards that became claimable.
        """
        for order in self.with_context(
            skip_payment_mode_rewards_refresh=True, skip_auto_refresh_coupons=True
        ):
            if not order.order_line:
                continue
            order._update_programs_and_rewards()
            order._apply_payment_mode_rewards()

    def _apply_payment_mode_rewards(self):
        self.ensure_one()
        claimable = self._get_claimable_rewards()
        applied_rewards = self.order_line.reward_id
        changed = False
        for coupon, rewards in claimable.items():
            if (
                coupon.program_id.trigger != "auto"
                or len(rewards) != 1
                or (rewards.reward_type == "product" and rewards.multi_product)
                or rewards in applied_rewards
            ):
                continue
            result = self._apply_program_reward(rewards, coupon)
            changed = changed or not (result and "error" in result)
        if changed:
            self._update_programs_and_rewards()
