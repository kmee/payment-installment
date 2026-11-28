# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class PaymentInstallmentPlan(models.Model):
    _inherit = "payment.installment.plan"

    journal_ids = fields.Many2many(
        comodel_name="account.journal",
        relation="payment_installment_plan_journal_rel",
        column1="plan_id",
        column2="journal_id",
        string="Journals",
        domain="[('type', 'in', ('bank', 'cash', 'credit'))]",
        check_company=True,
        help="Journals whose payments can be registered in installments with "
        "this plan, when no payment provider is involved: a card terminal that "
        "is not connected to Odoo, for instance.",
    )
    interest_account_id = fields.Many2one(
        comodel_name="account.account",
        string="Interest Account",
        check_company=True,
        help="Where the interest charged by the company goes when a posted "
        "invoice is paid: the payment settles the invoice and the interest is "
        "posted to this account.",
    )

    def _get_options(self, amount, currency):
        """Options charged by the company are only offered when the context
        says the document being paid can take the interest."""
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
        "Provider: the provider adds it to what it charges; the document being "
        "paid is not changed.\n"
        "Company: the company charges it and keeps it. On a sales order it is "
        "added to the order once the payment is confirmed; on a posted invoice "
        "it is posted to the interest account of the plan. Only offered when "
        "the whole document is paid.",
    )

    def _is_surcharge(self):
        self.ensure_one()
        return bool(
            self.interest_percent
            and self.interest_bearer == "customer"
            and self.interest_charged_by == "merchant"
        )
