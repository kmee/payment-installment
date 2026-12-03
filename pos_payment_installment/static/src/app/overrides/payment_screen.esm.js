import {PaymentScreen} from "@point_of_sale/app/screens/payment_screen/payment_screen";
import {makeAwaitable} from "@point_of_sale/app/store/make_awaitable_dialog";
import {patch} from "@web/core/utils/patch";
import {InstallmentPopup} from "@pos_payment_installment/app/popup/installment_popup.esm";
import {getInstallmentOptions} from "@pos_payment_installment/app/installment_options.esm";

patch(PaymentScreen.prototype, {
    onMounted() {
        super.onMounted(...arguments);
        // The cashier may have removed the surcharge line on the product screen.
        this.currentOrder.syncInstallmentSurcharge();
    },

    updateSelectedPaymentline() {
        const result = super.updateSelectedPaymentline(...arguments);
        const line = this.selectedPaymentLine;
        if (line?.installmentOptionLost) {
            // The plan no longer offers the option for the amount typed.
            line.installmentOptionLost = false;
            this.askInstallments(line);
        }
        return result;
    },

    async addNewPaymentLine() {
        const added = await super.addNewPaymentLine(...arguments);
        if (added) {
            await this.askInstallments(this.currentOrder.get_selected_paymentline());
        }
        return added;
    },

    /**
     * A payment method with an installment plan opens the popup with the
     * options for the amount of the new payment line. Without a plan, or for a
     * terminal that is connected to Odoo, nothing changes.
     */
    async askInstallments(line) {
        const paymentMethod = line?.payment_method_id;
        if (!paymentMethod || paymentMethod.use_payment_terminal) {
            return;
        }
        const plan = this.pos.getInstallmentPlan(paymentMethod);
        if (!plan || line.amount <= 0) {
            return;
        }
        const base = line.amount;
        const options = getInstallmentOptions(
            plan,
            base,
            this.pos.currency.decimal_places,
            this.pos.allowInstallmentSurcharge
        );
        const payload = await makeAwaitable(this.dialog, InstallmentPopup, {
            options,
            installments: line.installments,
        });
        if (!payload) {
            return;
        }
        line.setInstallments(plan, payload.installments, base, {
            payment_ref_no: payload.nsu,
            payment_method_authcode: payload.authcode,
            card_brand: payload.brand,
        });
        this.numberBuffer.reset();
    },
});
