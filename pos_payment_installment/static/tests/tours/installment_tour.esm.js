import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as PaymentScreen from "@point_of_sale/../tests/tours/utils/payment_screen_util";
import {registry} from "@web/core/registry";
import {getInstallmentOptions} from "@pos_payment_installment/app/installment_options.esm";

// The same plans and the same expected values as
// tests/test_installment_options.py: the rules live in Python and are ported to
// JavaScript, and a value that differs on one side fails on that side.
const parityPlan = {
    min_installment_amount: 5,
    line_ids: [
        {
            installments: 12,
            interest_percent: 10,
            interest_bearer: "customer",
            interest_charged_by: "merchant",
        },
        {
            installments: 3,
            interest_percent: 0,
            interest_bearer: "customer",
            interest_charged_by: "provider",
        },
        {
            installments: 10,
            interest_percent: 8,
            interest_bearer: "customer",
            interest_charged_by: "provider",
        },
        {
            installments: 6,
            interest_percent: 5,
            interest_bearer: "company",
            interest_charged_by: "provider",
        },
    ],
};
const tiePlan = {
    min_installment_amount: 0,
    line_ids: [
        {
            installments: 2,
            interest_percent: 5,
            interest_bearer: "customer",
            interest_charged_by: "provider",
        },
    ],
};
// Each case: plan, amount and [installments, installment amount, total,
// interest, bearer, charged by] of every option.
const parityCases = [
    [
        parityPlan,
        100,
        [
            [1, 100, 100, 0, false, false],
            [3, 33.33, 100, 0, false, false],
            [6, 16.67, 100, 5, "company", false],
            [10, 10.8, 108, 8, "customer", false],
            [12, 9.17, 110, 10, "customer", "merchant"],
        ],
    ],
    [
        parityPlan,
        30,
        [
            [1, 30, 30, 0, false, false],
            [3, 10, 30, 0, false, false],
            [6, 5, 30, 1.5, "company", false],
        ],
    ],
    [
        parityPlan,
        1200,
        [
            [1, 1200, 1200, 0, false, false],
            [3, 400, 1200, 0, false, false],
            [6, 200, 1200, 60, "company", false],
            [10, 129.6, 1296, 96, "customer", false],
            [12, 110, 1320, 120, "customer", "merchant"],
        ],
    ],
    [
        tiePlan,
        10.5,
        [
            [1, 10.5, 10.5, 0, false, false],
            [2, 5.52, 11.03, 0.53, "customer", false],
        ],
    ],
];

function assertOptionsParity() {
    for (const [plan, amount, expected] of parityCases) {
        const result = getInstallmentOptions(plan, amount, 2).map((option) => [
            option.installments,
            option.installment_amount,
            option.total_amount,
            option.interest_amount,
            option.interest_bearer,
            option.interest_charged_by || false,
        ]);
        if (JSON.stringify(result) !== JSON.stringify(expected)) {
            throw new Error(
                `Options of ${amount} differ from Python: ${JSON.stringify(result)}`
            );
        }
    }
}

function chooseInstallments(installments, label) {
    return [
        {
            content: "the installment popup is open",
            trigger: ".o_installment_popup",
        },
        {
            content: `the option of ${installments}x shows ${label}`,
            trigger: `.o_installment_option[data-installments='${installments}']:contains("${label}")`,
            run: "click",
        },
    ];
}

function confirmInstallments() {
    return [
        {
            content: "type the NSU",
            trigger: ".o_installment_popup input.o_installment_nsu",
            run: "edit 123456",
        },
        {
            content: "type the authorization code",
            trigger: ".o_installment_popup input.o_installment_authcode",
            run: "edit A1B2C3",
        },
        {
            content: "type the card brand",
            trigger: ".o_installment_popup input.o_installment_brand",
            run: "edit Visa",
        },
        {
            content: "confirm the installments",
            trigger: ".o_installment_popup .o_installment_confirm",
            run: "click",
        },
    ];
}

registry.category("web_tour.tours").add("PosPaymentInstallmentTour", {
    steps: () =>
        [
            Chrome.startPoS(),
            Dialog.confirm("Open Register"),
            {
                content: "the JavaScript options are the ones of the Python rules",
                trigger: "body",
                run: assertOptionsParity,
            },
            ProductScreen.addOrderline("Installment Item", "1"),
            ProductScreen.clickPayButton(),

            // Cash has no plan: nothing is asked.
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.selectedPaymentlineHas("Cash", "100.00"),
            PaymentScreen.clickPaymentlineDelButton("Cash", "100.00"),
            PaymentScreen.emptyPaymentlines("100.0"),

            // Interest charged by the store: the order grows, and shrinks back
            // when the payment line is removed.
            PaymentScreen.clickPaymentMethod("Card"),
            chooseInstallments(12, "110.00"),
            confirmInstallments(),
            PaymentScreen.selectedPaymentlineHas("Card", "110.00"),
            PaymentScreen.remainingIs("0.0"),
            PaymentScreen.totalIs("110.00"),
            PaymentScreen.clickPaymentlineDelButton("Card", "110.00"),
            PaymentScreen.emptyPaymentlines("100.0"),

            // Interest charged by the card issuer: the order is not changed.
            PaymentScreen.clickPaymentMethod("Card"),
            chooseInstallments(10, "10.80"),
            confirmInstallments(),
            PaymentScreen.selectedPaymentlineHas("Card", "100.00"),
            PaymentScreen.remainingIs("0.0"),
            PaymentScreen.validateButtonIsHighlighted(true),
            ProductScreen.finishOrder(),
        ].flat(),
});

registry.category("web_tour.tours").add("PosPaymentInstallmentSurchargeTour", {
    steps: () =>
        [
            Chrome.startPoS(),
            Dialog.confirm("Open Register"),
            ProductScreen.addOrderline("Installment Item", "1"),
            ProductScreen.clickPayButton(),
            PaymentScreen.clickPaymentMethod("Card"),
            chooseInstallments(12, "110.00"),
            confirmInstallments(),
            PaymentScreen.selectedPaymentlineHas("Card", "110.00"),
            PaymentScreen.remainingIs("0.0"),
            PaymentScreen.totalIs("110.00"),
            PaymentScreen.validateButtonIsHighlighted(true),
            ProductScreen.finishOrder(),
        ].flat(),
});
