The customer opens the sales order on the portal (or reaches the payment step
of the eCommerce checkout), picks the payment method and the number of
installments, and pays.

- With an option charged by the company, the payer is charged the order total
  plus the interest. When the payment is authorized or done, the order gets a
  line such as *Installment Surcharge (12x)* and is confirmed.
- With any other option, the order is left alone.
- Paying again after an abandoned or refused payment starts from the same
  order: nothing was added to it.

The options charged by the company are only offered when the whole order is
being paid and has no payment yet. A down payment or a partial payment keeps the
other options. A copied order does not copy the surcharge line.
