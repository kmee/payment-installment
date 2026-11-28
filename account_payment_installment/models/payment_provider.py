# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class PaymentProvider(models.Model):
    _inherit = "payment.provider"

    def _get_document_installment_options(
        self, payment_method, amount, currency, **documents
    ):
        """Return the options of the selector, with the ones charged by the
        company when the document being paid can take the interest.

        :param dict documents: The ids of the documents of the payment form,
            such as `invoice_id`.
        """
        self.ensure_one()
        provider = self
        if self._can_take_installment_surcharge(payment_method, amount, **documents):
            provider = self.with_context(installment_allow_surcharge=True)
        return provider._get_installment_options(payment_method, amount, currency)

    def _can_take_installment_surcharge(
        self, payment_method, amount, invoice_id=None, **documents
    ):
        invoice = self.env["account.move"].sudo().browse(invoice_id).exists()
        return bool(
            invoice
            and invoice._can_take_installment_surcharge(amount)
            and self._get_installment_plan(payment_method).interest_account_id
        )

    def _get_installment_surcharge_values(self, payment_method, **documents):
        """Return what the transaction needs to know about the interest charged
        by the company, for the document paid."""
        plan = self._get_installment_plan(payment_method)
        return {"installment_interest_account_id": plan.interest_account_id.id}
