# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo import Command
from odoo.tests import tagged

from odoo.addons.account_payment.tests.common import AccountPaymentCommon

REQUEST = (
    "odoo.addons.payment_mercado_pago.models.payment_provider.PaymentProvider"
    "._mercado_pago_make_request"
)


@tagged("post_install", "-at_install")
class TestMercadoPagoSurcharge(AccountPaymentCommon):
    """The interest charged by the company on a posted invoice, paid at Mercado
    Pago, which adds its own interest on top: the invoice is settled by the
    amount and the interest of the company goes to the interest account."""

    chart_template = "generic_coa"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # The dummy provider, with its journal and payment method lines, plays
        # the Mercado Pago provider.
        cls.provider.write(
            {
                "code": "mercado_pago",
                "mercado_pago_access_token": "TEST-4850554046279901-TEST-TEST",
            }
        )
        cls.interest_account = cls.env["account.account"].create(
            {"code": "701483", "name": "Interest", "account_type": "income_other"}
        )
        cls.invoice = cls.init_invoice(
            "out_invoice",
            partner=cls.partner,
            amounts=[1200.0],
            taxes=cls.env["account.tax"],
            currency=cls.currency,
            post=True,
        )

    def test_invoice_is_settled_and_the_interest_of_the_company_kept(self):
        tx = self._create_transaction(
            "redirect",
            amount=1320.0,
            installments=12,
            installment_interest_amount=120.0,
            installment_interest_bearer="customer",
            installment_interest_charged_by="merchant",
            installment_interest_account_id=self.interest_account.id,
            invoice_ids=[Command.set(self.invoice.ids)],
        )
        payment_data = {
            "status": "approved",
            "external_reference": tx.reference,
            "installments": 12,
            "transaction_details": {"total_paid_amount": 1500.0},
        }
        with patch(REQUEST, return_value=payment_data):
            tx._process_notification_data(
                {"external_reference": tx.reference, "payment_id": "123456"}
            )
        self.assertEqual(tx.state, "done")
        self.assertEqual(tx.installment_interest_amount, 120.0)
        self.assertEqual(tx.installment_interest_charged_by, "merchant")
        self.assertEqual(tx.amount_charged, 1500.0)
        tx._post_process()
        payment = tx.payment_id
        self.assertEqual(payment.amount, 1320.0)
        self.assertEqual(self.invoice.amount_residual, 0.0)
        interest = payment.move_id.line_ids.filtered(
            lambda line: line.account_id == self.interest_account
        )
        self.assertEqual(interest.credit, 120.0)
