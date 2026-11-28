# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class AccountPaymentRegister(models.TransientModel):
    _name = "account.payment.register"
    _inherit = ["account.payment.register", "payment.card.mixin"]

    installment_plan_id = fields.Many2one(
        comodel_name="payment.installment.plan",
        compute="_compute_installment_plan_id",
    )
    installment_plan_line_id = fields.Many2one(
        comodel_name="payment.installment.plan.line",
        string="Installments",
        domain="[('plan_id', '=', installment_plan_id)]",
        compute="_compute_installment_plan_line_id",
        store=True,
        readonly=False,
        help="Leave empty for a payment in a single installment.",
    )

    @api.depends("journal_id", "payment_type", "can_edit_wizard")
    def _compute_installment_plan_id(self):
        for wizard in self:
            plan = self.env["payment.installment.plan"]
            if (
                wizard.journal_id
                and wizard.payment_type == "inbound"
                and wizard.can_edit_wizard
            ):
                plan = wizard.journal_id._get_installment_plan()
            wizard.installment_plan_id = plan

    @api.depends("journal_id")
    def _compute_installment_plan_line_id(self):
        for wizard in self:
            if wizard.installment_plan_line_id.plan_id != wizard.installment_plan_id:
                wizard.installment_plan_line_id = False

    def _can_take_installment_surcharge(self):
        self.ensure_one()
        invoices = self.line_ids.move_id
        return bool(
            len(invoices) == 1
            and self.installment_plan_id.interest_account_id
            and invoices._can_take_installment_surcharge(self.amount)
        )

    def _get_installment_payment_values(self):
        self.ensure_one()
        values = self._get_card_values()
        line = self.installment_plan_line_id
        if not line:
            return values
        plan = line.plan_id.with_context(
            installment_allow_surcharge=self._can_take_installment_surcharge()
        )
        options = plan._get_options(self.amount, self.currency_id)
        option = next(
            (opt for opt in options if opt["installments"] == line.installments), None
        )
        if not option:
            raise UserError(
                _(
                    "Paying %(amount)s in %(count)s installments is not available "
                    "with this plan.",
                    amount=self.currency_id.format(self.amount),
                    count=line.installments,
                )
            )
        values.update(
            {
                "installments": option["installments"],
                "installment_interest_amount": option["interest_amount"],
                "installment_interest_bearer": option["interest_bearer"],
                "installment_interest_charged_by": option.get("interest_charged_by"),
            }
        )
        return values

    def _create_payment_vals_from_wizard(self, batch_result):
        payment_vals = super()._create_payment_vals_from_wizard(batch_result)
        if self.payment_type != "inbound":
            return payment_vals
        values = self._get_installment_payment_values()
        payment_vals.update(values)
        if values.get("installment_interest_charged_by") == "merchant":
            interest = values["installment_interest_amount"]
            payment_vals["amount"] = self.currency_id.round(self.amount + interest)
            payment_vals["write_off_line_vals"] = [
                *payment_vals.get("write_off_line_vals", []),
                {
                    "name": _("Installment interest (%sx)", values["installments"]),
                    "account_id": self.installment_plan_id.interest_account_id.id,
                    "partner_id": self.partner_id.id,
                    "amount_currency": -interest,
                    "balance": -self.currency_id._convert(
                        interest,
                        self.company_id.currency_id,
                        self.company_id,
                        self.payment_date,
                    ),
                },
            ]
        return payment_vals
