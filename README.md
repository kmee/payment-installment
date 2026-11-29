
<!-- /!\ Non OCA Context : Set here the badge of your runbot / runboat instance. -->
[![Pre-commit Status](https://github.com/kmee/payment-installment/actions/workflows/pre-commit.yml/badge.svg?branch=18.0)](https://github.com/kmee/payment-installment/actions/workflows/pre-commit.yml?query=branch%3A18.0)
[![Build Status](https://github.com/kmee/payment-installment/actions/workflows/test.yml/badge.svg?branch=18.0)](https://github.com/kmee/payment-installment/actions/workflows/test.yml?query=branch%3A18.0)
[![codecov](https://codecov.io/gh/kmee/payment-installment/branch/18.0/graph/badge.svg)](https://codecov.io/gh/kmee/payment-installment)
<!-- /!\ Non OCA Context : Set here the badge of your translation instance. -->

<!-- /!\ do not modify above this line -->

# Payment Installments

Card payments in installments for Odoo: plans, checkout, accounting, card receivables and the Brazilian bridge

This repository keeps the whole feature together, tested as one, while each
module is proposed to the OCA repository where it belongs. The modules are
meant to leave this repository once they are merged upstream.

| Module | Depends on | Proposed to |
|---|---|---|
| `payment_installment` | `payment` (Odoo) | OCA/account-payment |
| `account_payment_installment` | `account_payment` (Odoo), `payment_installment` | OCA/account-payment |
| `account_card_receivable` | `account_payment_installment` | OCA/account-payment |
| `sale_payment_installment` | `sale` (Odoo), `account_payment_installment` | OCA/sale-workflow |
| `pos_payment_installment` | `point_of_sale` (Odoo), `account_payment_installment` | OCA/pos |
| `sale_loyalty_payment_mode` | `sale_loyalty` (Odoo), `account_payment_sale` (OCA/bank-payment) | OCA/sale-promotion |
| `l10n_br_sale_payment_installment` | `l10n_br_sale` (OCA/l10n-brazil), `sale_payment_installment` | OCA/l10n-brazil |

Where the dependencies come from:

- Odoo modules (`payment`, `account_payment`, `sale`): Odoo 18.0 Community.
- `l10n_br_sale` and the modules it needs (`l10n_br_account`, `l10n_br_fiscal`,
  `l10n_br_base`, `l10n_br_coa`, and `uom_alias` from OCA/product-attribute):
  installed from PyPI by the CI, as for any OCA repository. On a server, they
  come from the OCA/l10n-brazil and OCA/product-attribute repositories, branch
  18.0, in the addons path.
- Sales orders without a fiscal operation in a database with the Brazilian
  localization need OCA/l10n-brazil#5733 (the order total is zero without it),
  until it is merged.

No provider module is shipped yet: a provider declares `support_installments`
and sends the number of installments to its gateway. The first one planned is
the glue for the Mercado Pago provider of Odoo.

<!-- /!\ do not modify below this line -->

<!-- prettier-ignore-start -->

[//]: # (addons)

This part will be replaced when running the oca-gen-addons-table script from OCA/maintainer-tools.

[//]: # (end addons)

<!-- prettier-ignore-end -->

## Licenses

This repository is licensed under [AGPL-3.0](LICENSE).

However, each module can have a totally different license, as long as they adhere to KMEE
policy. Consult each module's `__manifest__.py` file, which contains a `license` key
that explains its license.

----
<!-- /!\ Non OCA Context : Set here the full description of your organization. -->
