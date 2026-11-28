# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    installment_surcharge_product_id = fields.Many2one(
        comodel_name="product.product", readonly=True, copy=False
    )

    def _check_amount_and_confirm_order(self):
        """Add the surcharge to the order once its payment is confirmed, so
        that an abandoned or refused payment leaves the order untouched."""
        for tx in self.filtered(
            lambda tx: tx.installment_surcharge_product_id
            and len(tx.sale_order_ids) == 1
        ):
            order = tx.sale_order_ids
            if order.state in ("draft", "sent") and not order.locked:
                order._set_installment_surcharge(
                    tx.installment_surcharge_product_id,
                    tx.installments,
                    tx.installment_interest_amount,
                )
        return super()._check_amount_and_confirm_order()
