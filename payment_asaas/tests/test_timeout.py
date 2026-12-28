# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import Mock, patch

import requests

from odoo.tests import tagged
from odoo.tools import mute_logger

from .common import CARD, CUSTOMER_FOUND, DEVICE, AsaasCommon, payment_data

REQUESTS = "odoo.addons.payment_asaas.models.payment_provider.requests.request"
PROVIDER_LOGGER = "odoo.addons.payment_asaas.models.payment_provider"


@tagged("post_install", "-at_install")
class TestTimeout(AsaasCommon):
    """Asaas charges the card, but its answer does not arrive in time.

    The request was already sent: only Asaas knows if the card was charged, and it
    finds the charge by the `externalReference`, the reference of the transaction.
    """

    def _pay_without_answer(self, tx, charges):
        """Pay with a POST that times out; `charges` is what Asaas has afterwards."""

        def fake(method, url, **kwargs):
            if method == "POST" and url.endswith("/payments"):
                raise requests.exceptions.ReadTimeout("Read timed out. (60)")
            if isinstance(charges, Exception) and "/payments" in url:
                raise charges
            content = {"data": charges} if "/payments" in url else CUSTOMER_FOUND
            return Mock(ok=True, status_code=200, json=lambda: content)

        with patch(REQUESTS, side_effect=fake) as request, mute_logger(PROVIDER_LOGGER):
            result = tx._asaas_send_card_payment(CARD, DEVICE, "200.100.50.25")
        posts = [
            call
            for call in request.call_args_list
            if call.args[0] == "POST" and call.args[1].endswith("/payments")
        ]
        self.assertEqual(len(posts), 1, "the card must be charged only once")
        return result

    def test_charge_confirmed_after_the_timeout(self):
        tx = self._create_transaction("direct")
        result = self._pay_without_answer(tx, [payment_data()])
        self.assertEqual(tx.state, "done")
        self.assertEqual(tx.provider_reference, "pay_1")
        self.assertFalse(result["error"])

    def test_installments_confirmed_after_the_timeout(self):
        tx = self._create_transaction("direct", installments=3)
        charges = [
            payment_data(id=f"pay_{number}", installment="ins_1", value=400.0)
            for number in (3, 2, 1)
        ]
        self._pay_without_answer(tx, charges)
        self.assertEqual(tx.state, "done")
        self.assertEqual(tx.asaas_installment_id, "ins_1")

    def test_unknown_result_is_not_an_error(self):
        """Asaas does not answer the query either: the payer may have been charged."""
        tx = self._create_transaction("direct")
        self._pay_without_answer(tx, requests.exceptions.ReadTimeout())
        self.assertEqual(tx.state, "pending")
