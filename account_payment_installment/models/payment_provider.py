# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    def _can_take_installment_surcharge(
        self, payment_method, amount, invoice_id=None, **documents
    ):
        invoice = self.env["account.move"].sudo().browse(invoice_id).exists()
        if not invoice:
            return super()._can_take_installment_surcharge(
                payment_method, amount, **documents
            )
        return bool(
            invoice._can_take_installment_surcharge(amount)
            and self._get_installment_plan(payment_method).interest_account_id
        )

    def _get_installment_surcharge_values(
        self, payment_method, invoice_id=None, **documents
    ):
        values = super()._get_installment_surcharge_values(payment_method, **documents)
        if invoice_id:
            plan = self._get_installment_plan(payment_method)
            values["installment_interest_account_id"] = plan.interest_account_id.id
        return values
