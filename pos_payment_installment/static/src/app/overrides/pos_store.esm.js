import {PosStore} from "@point_of_sale/app/store/pos_store";
import {patch} from "@web/core/utils/patch";

patch(PosStore.prototype, {
    /**
     * The installment plan of a payment method, if there is one.
     */
    getInstallmentPlan(paymentMethod) {
        return this.models["payment.installment.plan"]?.find((plan) =>
            plan.pos_payment_method_ids.some((method) => method.id === paymentMethod.id)
        );
    },
});
