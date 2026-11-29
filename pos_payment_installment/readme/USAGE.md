On the payment screen, pick a payment method that has a plan. A window lists the
options for the amount of the new payment line: the single payment and each
option of the plan whose installment is not below the minimum of the plan. The
cashier picks one and can type the NSU, the authorization code and the brand of
the card receipt. Without a plan, nothing changes.

**Interest charged by the card issuer.** The payment keeps its amount and the
order is not changed. The number of installments, the plan and the interest are
registered on the payment, with the card data (in the standard fields of the
Point of Sale payment: *Payment reference number*, *Payment APPR Code* and
*Brand of card*).

**Interest charged by the store.** The interest is calculated only on the part
of the order paid in installments with that option. The order gets a line with
the surcharge product for the interest, the total grows by exactly that amount,
and the payment line covers the base plus the interest. When the cashier changes
the amount of the payment line, the interest follows; when the line is removed,
the surcharge line goes away. With several payment lines, one surcharge line
sums the interest of all of them.

The rules of the options are written in Python (`_get_options` of the plan) and
ported to JavaScript for the Point of Sale. The tests of both sides pin the same
values, so a rule changed on one side only fails the tests of the other.

When the payment method splits the transactions, closing the session creates an
accounting payment for each Point of Sale payment, and it receives the
installments, the interest and the card data (brand, NSU and authorization code
of the *Account Payment Installments* module).
