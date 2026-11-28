- Not confirmed in the Asaas documentation: the NSU and the authorization code
  of the card (the module records `nsu` and `authorizationCode` if the
  charge returns them); whether `callbackUrl` accepts a query string (the
  reference goes in the path); the exact `refunds` answer of the installment
  refund.
- The 3D Secure challenge cannot be tested in the Asaas sandbox (all payments are
  approved there), so only the answers documented by Asaas are simulated.
- Void of a pre-authorization (there is no such request in the API) and manual
  capture of a payment in installments.
- A refund done in the Asaas panel on a payment in installments is only logged on
  the transaction, because the webhook comes once per installment.
- A refund in Odoo is sent for the amount of the transaction: the interest paid
  by the payer is only returned by a full refund.
- Saving a card without a charge (validation) with
  `/v3/creditCard/tokenizeCreditCard`.
- Debit card, which Asaas only accepts in its own invoice page.
- Boleto and Pix (see `l10n_br_payment_brbank`).
