# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import Mock, patch

import requests
from urllib3.exceptions import ProtocolError

from odoo.tests import tagged
from odoo.tools import mute_logger

from ..const import QUERY_TIMEOUT
from .common import CARD, CUSTOMER_FOUND, DEVICE, AsaasCommon, payment_data

REQUESTS = "odoo.addons.payment_asaas.models.payment_provider.requests.request"
PROVIDER_LOGGER = "odoo.addons.payment_asaas.models.payment_provider"


@tagged("post_install", "-at_install")
class TestTimeout(AsaasCommon):
    """Asaas charges the card, but its answer does not arrive in time.

    The request was already sent: only Asaas knows if the card was charged, and it
    finds the charge by the `externalReference`, the reference of the transaction.
    """

    def _pay_without_answer(self, tx, charges, error=None):
        """Pay with a POST that times out; `charges` is what Asaas has afterwards."""
        error = error or requests.exceptions.ReadTimeout("Read timed out. (60)")

        def fake(method, url, **kwargs):
            if method == "POST" and url.endswith("/payments"):
                raise error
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
        query = request.call_args_list[-1]
        if query.args[0] == "GET" and query.args[1].endswith("/payments"):
            self.assertEqual(query.kwargs["timeout"], QUERY_TIMEOUT)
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

    def test_webhook_after_the_unknown_result(self):
        tx = self._create_transaction("direct")
        self._pay_without_answer(tx, [])
        self.assertEqual(tx.state, "pending")
        self._notify(tx, "PAYMENT_CONFIRMED")
        self.assertEqual(tx.state, "done")
        self.assertEqual(tx.provider_reference, "pay_1")

    def test_query_after_the_unknown_result(self):
        tx = self._create_transaction("direct")
        self._pay_without_answer(tx, [])
        calls = self._mock_api({("GET", "/payments"): {"data": [payment_data()]}})
        tx._asaas_fetch_payment()
        self.assertEqual(calls[0][3], {"externalReference": "ASAAS-TEST-1"})
        self.assertEqual(tx.state, "done")

    def test_first_installment_is_kept(self):
        tx = self._create_transaction("direct", installments=3)
        charges = [
            payment_data(id=f"pay_{n}", installment="ins_1", installmentNumber=n)
            for n in (3, 2, 1)
        ]
        self._pay_without_answer(tx, charges)
        self.assertEqual(tx.provider_reference, "pay_1")

    def test_challenge_found_after_the_timeout(self):
        url = "https://sandbox.asaas.com/3ds/1"
        tx = self._create_transaction("direct")
        result = self._pay_without_answer(
            tx, [payment_data(status="PENDING", threeDSecureChallengeUrl=url)]
        )
        self.assertEqual(tx.state, "pending")
        self.assertEqual(result["challenge_url"], url)

    def test_dropped_connection_is_not_an_error(self):
        tx = self._create_transaction("direct")
        dropped = requests.exceptions.ConnectionError(ProtocolError("aborted"))
        self._pay_without_answer(tx, [payment_data()], error=dropped)
        self.assertEqual(tx.state, "done")

    def test_request_never_sent_is_an_error(self):
        """Nothing was charged: the payer may try again."""
        tx = self._create_transaction("direct")
        result = self._pay_without_answer(
            tx, [], error=requests.exceptions.ConnectTimeout()
        )
        self.assertEqual(tx.state, "error")
        self.assertTrue(result["error"])
