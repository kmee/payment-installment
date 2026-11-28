# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _
from odoo.exceptions import ValidationError
from odoo.http import request

from odoo.addons.payment_installment.controllers import (
    portal as installment_portal,
)


class PaymentPortal(installment_portal.PaymentPortal):
    def _create_transaction(
        self, *args, installments=None, custom_create_values=None, **kwargs
    ):
        """When the payer picks an option charged by the company, the
        transaction is created for the order total plus the interest. The order
        itself only gets the surcharge once the payment is confirmed."""
        installments = int(installments or 1)
        order_sudo = self._get_installment_sale_order(custom_create_values)
        if (
            installments > 1
            and order_sudo
            and order_sudo._can_take_installment_surcharge(kwargs.get("amount"))
        ):
            request.update_context(installment_allow_surcharge=True)
            option = self._get_installment_option(installments, **kwargs)
            if option.get("interest_charged_by") == "merchant":
                provider_sudo = (
                    request.env["payment.provider"]
                    .sudo()
                    .browse(kwargs.get("provider_id"))
                )
                plan = provider_sudo._get_installment_plan(
                    request.env["payment.method"]
                    .sudo()
                    .browse(kwargs.get("payment_method_id"))
                )
                if not plan.surcharge_product_id:
                    raise ValidationError(
                        _("The installment plan has no surcharge product.")
                    )
                kwargs["amount"] = order_sudo.amount_total + option["interest_amount"]
                custom_create_values = {
                    **(custom_create_values or {}),
                    "installments": installments,
                    "installment_interest_amount": option["interest_amount"],
                    "installment_interest_bearer": "customer",
                    "installment_interest_charged_by": "merchant",
                    "installment_surcharge_product_id": plan.surcharge_product_id.id,
                }
                installments = None
        return super()._create_transaction(
            *args,
            installments=installments,
            custom_create_values=custom_create_values,
            **kwargs,
        )

    @staticmethod
    def _get_installment_sale_order(custom_create_values):
        """Return the single sales order the transaction is created for, if any."""
        commands = (custom_create_values or {}).get("sale_order_ids") or []
        order_ids = [
            order_id
            for command in commands
            if command[0] == 6
            for order_id in command[2]
        ]
        if len(order_ids) != 1:
            return request.env["sale.order"]
        return request.env["sale.order"].sudo().browse(order_ids).exists()
