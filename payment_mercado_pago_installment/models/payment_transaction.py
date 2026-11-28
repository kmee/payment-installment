# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models

# Mercado Pago card codes that differ from the codes of the payment methods.
BRAND_CODES = {
    "master": "mastercard",
    "debmaster": "mastercard",
    "debvisa": "visa",
    "debelo": "elo",
}


class PaymentTransaction(models.Model):
    _inherit = "payment.transaction"

    def _mercado_pago_prepare_preference_request_payload(self):
        """The checkout offers the installments chosen on the payment form."""
        payload = super()._mercado_pago_prepare_preference_request_payload()
        if self.installments > 1:
            payload["payment_methods"] = {
                **payload.get("payment_methods", {}),
                "installments": self.installments,
                "default_installments": self.installments,
            }
        return payload

    def _process_notification_data(self, notification_data):
        super()._process_notification_data(notification_data)
        if self.provider_code != "mercado_pago" or not self.provider_reference:
            return
        payment = self.provider_id._mercado_pago_make_request(
            f"/v1/payments/{self.provider_reference}", method="GET"
        )
        self.write(self._mercado_pago_get_installment_values(payment))

    def _mercado_pago_get_installment_values(self, payment):
        """What Mercado Pago actually charged: installments, total paid, interest
        and the card data."""
        self.ensure_one()
        values = {}
        installments = payment.get("installments")
        if installments:
            values["installments"] = installments
        details = payment.get("transaction_details") or {}
        total_paid = details.get("total_paid_amount")
        if total_paid:
            interest = self.currency_id.round(total_paid - self.amount)
            if self.currency_id.compare_amounts(interest, 0.0) > 0:
                values.update(
                    {
                        "installment_interest_amount": interest,
                        "installment_interest_bearer": "customer",
                        "installment_interest_charged_by": "provider",
                    }
                )
            values["amount_charged"] = total_paid
        if payment.get("authorization_code"):
            values["authorization_code"] = payment["authorization_code"]
        brand_code = payment.get("payment_method_id")
        if brand_code:
            brand = self.env["payment.method"].search(
                [
                    ("code", "=", BRAND_CODES.get(brand_code, brand_code)),
                    ("is_primary", "=", False),
                ],
                limit=1,
            )
            if brand:
                values["card_brand_id"] = brand.id
        return values
