import {PosPayment} from "@point_of_sale/app/models/pos_payment";
import {patch} from "@web/core/utils/patch";
import {floatIsZero, roundDecimals} from "@web/core/utils/numbers";
import {
    getInstallmentOptions,
    getSurchargeAmount,
} from "@pos_payment_installment/app/installment_options.esm";

patch(PosPayment.prototype, {
    setup(vals) {
        super.setup(...arguments);
        this.installments = vals.installments || 1;
    },

    /**
     * Whether the payment carries interest the store charges: the payment
     * amount includes it and the order has a line for it.
     */
    get hasInstallmentSurcharge() {
        return (
            this.installment_interest_charged_by === "merchant" &&
            this.installment_interest_bearer === "customer" &&
            !floatIsZero(
                this.installment_interest_amount || 0,
                this.pos_order_id.currency.decimal_places
            )
        );
    },

    /**
     * Pay `base` of the order in installments, with the card data the cashier
     * typed (the terminal is not connected to Odoo). The amount of the payment
     * becomes the base plus the interest the store charges, and the order gets
     * the line for that interest.
     */
    setInstallments(plan, installments, amount, card = {}) {
        const order = this.pos_order_id;
        const decimals = order.currency.decimal_places;
        const base = roundDecimals(parseFloat(amount) || 0, decimals);
        const option =
            plan && installments > 1
                ? getInstallmentOptions(plan, base, decimals).find(
                      (candidate) => candidate.installments === installments
                  )
                : null;
        const values = {
            installment_plan_id: option ? plan : false,
            installments: option ? option.installments : 1,
            installment_interest_amount: option ? option.interest_amount : 0,
            installment_interest_bearer: option ? option.interest_bearer : false,
            installment_interest_charged_by:
                option && option.interest_bearer === "customer"
                    ? option.interest_charged_by || "provider"
                    : false,
            amount: roundDecimals(base + getSurchargeAmount(option), decimals),
        };
        if (card.payment_ref_no) {
            values.payment_ref_no = card.payment_ref_no;
        }
        if (card.payment_method_authcode) {
            values.payment_method_authcode = card.payment_method_authcode;
        }
        if (card.card_brand) {
            values.card_brand = card.card_brand;
        }
        this.update(values);
        order.syncInstallmentSurcharge();
    },

    set_amount(value) {
        if (!this.hasInstallmentSurcharge) {
            return super.set_amount(...arguments);
        }
        // The cashier types what the payment pays of the order: the interest
        // follows the amount.
        this.pos_order_id.assert_editable();
        this.setInstallments(this.installment_plan_id, this.installments, value);
    },

    export_for_printing() {
        const result = super.export_for_printing(...arguments);
        if (this.installments > 1) {
            result.name = `${result.name} ${this.installments}x`;
        }
        return result;
    },
});
