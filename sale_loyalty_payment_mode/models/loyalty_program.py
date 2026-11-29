# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class LoyaltyProgram(models.Model):
    _inherit = "loyalty.program"

    payment_mode_ids = fields.Many2many(
        comodel_name="account.payment.mode",
        string="Payment Modes",
        domain="[('payment_type', '=', 'inbound')]",
        help="Restrict the program to orders paid with one of these payment "
        "modes. Leave empty to make it available for any payment mode.",
    )

    def _is_payment_mode_allowed(self, payment_mode):
        """Whether an order paid with payment_mode can use this program."""
        self.ensure_one()
        return not self.payment_mode_ids or payment_mode in self.payment_mode_ids
