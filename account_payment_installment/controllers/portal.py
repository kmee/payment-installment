# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.http import request

from odoo.addons.payment_installment.controllers import (
    portal as installment_portal,
)


class PaymentPortal(installment_portal.PaymentPortal):
    def _create_transaction(
        self, *args, installments=None, custom_create_values=None, **kwargs
    ):
        """When the payer picks an option whose interest the company charges,
        the transaction is created for the amount plus the interest."""
        installments = int(installments or 1)
        if installments > 1:
            provider_sudo = (
                request.env["payment.provider"].sudo().browse(kwargs.get("provider_id"))
            )
            method_sudo = (
                request.env["payment.method"]
                .sudo()
                .browse(kwargs.get("payment_method_id"))
            )
            documents = self._get_installment_documents(custom_create_values, kwargs)
            if provider_sudo._can_take_installment_surcharge(
                method_sudo, kwargs.get("amount"), **documents
            ):
                request.update_context(installment_allow_surcharge=True)
                option = self._get_installment_option(installments, **kwargs)
                if option.get("interest_charged_by") == "merchant":
                    currency = request.env["res.currency"].browse(
                        kwargs.get("currency_id")
                    )
                    kwargs["amount"] = currency.round(
                        kwargs["amount"] + option["interest_amount"]
                    )
                    custom_create_values = {
                        **(custom_create_values or {}),
                        "installments": installments,
                        "installment_interest_amount": option["interest_amount"],
                        "installment_interest_bearer": "customer",
                        "installment_interest_charged_by": "merchant",
                        **provider_sudo._get_installment_surcharge_values(
                            method_sudo, **documents
                        ),
                    }
                    installments = None
        return super()._create_transaction(
            *args,
            installments=installments,
            custom_create_values=custom_create_values,
            **kwargs,
        )

    @classmethod
    def _get_installment_documents(cls, custom_create_values, kwargs):
        """Return the ids of the single document paid, by kind."""
        return {
            "invoice_id": cls._get_single_document_id(
                custom_create_values, "invoice_ids"
            )
            or kwargs.get("invoice_id")
        }

    @staticmethod
    def _get_single_document_id(custom_create_values, field_name):
        commands = (custom_create_values or {}).get(field_name) or []
        ids = [
            record_id
            for command in commands
            if command[0] == 6
            for record_id in command[2]
        ]
        return ids[0] if len(ids) == 1 else None
