# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.tests import tagged

from odoo.addons.payment_mercado_pago.tests.common import MercadoPagoCommon

REQUEST = (
    "odoo.addons.payment_mercado_pago.models.payment_provider.PaymentProvider"
    "._mercado_pago_make_request"
)


@tagged("post_install", "-at_install")
class TestMercadoPagoInstallments(MercadoPagoCommon):
    def test_provider_supports_installments(self):
        self.assertTrue(self.provider.support_installments)

    def test_preference_offers_the_chosen_installments(self):
        tx = self._create_transaction("redirect")
        payload = tx._mercado_pago_prepare_preference_request_payload()
        self.assertEqual(payload["payment_methods"]["installments"], 1)
        tx.installments = 6
        payload = tx._mercado_pago_prepare_preference_request_payload()
        self.assertEqual(payload["payment_methods"]["installments"], 6)
        self.assertEqual(payload["payment_methods"]["default_installments"], 6)

    def test_notification_records_what_was_charged(self):
        tx = self._create_transaction("redirect", amount=1000.0)
        brand = self.env["payment.method"].search(
            [("code", "=", "mastercard"), ("is_primary", "=", False)], limit=1
        )
        payment = {
            **self.verification_data,
            "installments": 6,
            "transaction_details": {"total_paid_amount": 1080.0},
            "authorization_code": "A1B2C3",
            "payment_method_id": "master",
        }
        with patch(REQUEST, return_value=payment):
            tx._process_notification_data(self.redirect_notification_data)
        self.assertEqual(tx.state, "done")
        self.assertEqual(tx.installments, 6)
        self.assertEqual(tx.amount_charged, 1080.0)
        self.assertEqual(tx.installment_amount, 180.0)
        self.assertEqual(tx.installment_interest_amount, 80.0)
        self.assertEqual(tx.installment_interest_bearer, "customer")
        self.assertEqual(tx.installment_interest_charged_by, "provider")
        self.assertEqual(tx.authorization_code, "A1B2C3")
        self.assertEqual(tx.card_brand_id, brand)

    def test_notification_without_installment_data(self):
        tx = self._create_transaction("redirect", amount=1000.0)
        with patch(REQUEST, return_value=self.verification_data):
            tx._process_notification_data(self.redirect_notification_data)
        self.assertEqual(tx.installments, 1)
        self.assertEqual(tx.amount_charged, 1000.0)
        self.assertFalse(tx.installment_interest_amount)
