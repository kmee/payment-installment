# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    def _get_sale_installment_options(
        self, payment_method, amount, currency, sale_order_id
    ):
        """Return the options of the selector, with the surcharge ones when a
        sales order is paid in full."""
        self.ensure_one()
        order = self.env["sale.order"].sudo().browse(sale_order_id).exists()
        provider = self
        if order and order._can_take_installment_surcharge(amount):
            provider = self.with_context(installment_allow_surcharge=True)
        return provider._get_installment_options(payment_method, amount, currency)
