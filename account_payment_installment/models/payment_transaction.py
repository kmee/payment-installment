# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class PaymentTransaction(models.Model):
    _name = "payment.transaction"
    _inherit = ["payment.transaction", "payment.card.mixin"]

    def _create_payment(self, **extra_create_values):
        values = {
            "installments": self.installments,
            "installment_interest_amount": self.installment_interest_amount,
            "installment_interest_bearer": self.installment_interest_bearer,
            "amount_charged": self.amount_charged,
            **self._get_card_values(),
        }
        return super()._create_payment(**{**values, **extra_create_values})
