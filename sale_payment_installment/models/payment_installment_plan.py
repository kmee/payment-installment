# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class PaymentInstallmentPlan(models.Model):
    _inherit = "payment.installment.plan"

    surcharge_product_id = fields.Many2one(
        comodel_name="product.product",
        string="Surcharge Product",
        domain="[('type', '=', 'service')]",
        default=lambda self: self.env.ref(
            "sale_payment_installment.product_installment_surcharge",
            raise_if_not_found=False,
        ),
        help="Product of the line added to the sales order for the interest "
        "charged by the company; its income account receives the interest.",
    )

    def _get_options(self, amount, currency):
        """Options charged by the company are only offered when the context
        says the document being paid can take the surcharge."""
        options = super()._get_options(amount, currency)
        surcharge = set(
            self.line_ids.filtered(lambda line: line._is_surcharge()).mapped(
                "installments"
            )
        )
        allowed = self.env.context.get("installment_allow_surcharge")
        result = []
        for option in options:
            if option["installments"] in surcharge:
                if not allowed:
                    continue
                option["interest_charged_by"] = "merchant"
            result.append(option)
        return result


class PaymentInstallmentPlanLine(models.Model):
    _inherit = "payment.installment.plan.line"

    interest_charged_by = fields.Selection(
        selection=[("provider", "Provider"), ("merchant", "Company")],
        required=True,
        default="provider",
        help="Who charges the interest paid by the customer.\n"
        "Provider: the provider adds it to what it charges; the order is not "
        "changed.\n"
        "Company: it is added to the sales order as a surcharge once the "
        "payment is confirmed. Only offered when the whole order is paid.",
    )

    def _is_surcharge(self):
        self.ensure_one()
        return bool(
            self.interest_percent
            and self.interest_bearer == "customer"
            and self.interest_charged_by == "merchant"
        )
