**The acquirer.** Its accounts and the rules of the contract: per kind of
payment and range of installments, the fee, the days to the first settlement,
the interval and whether the sale is paid at once.

![Card acquirer and its rules](../static/description/acquirer.png)

**The receivables.** Payments in a journal of the acquirer open the receivables
by themselves, one per settlement the acquirer will make. Below, a sale of
1,200.00 in 3x financed by the company opens three receivables of 400.00, one a
month; a sale in 10x financed by the issuer opens a single one, paid at once.
They are listed in *Accounting > Customers > Card Receivables*.

![Card receivables](../static/description/receivables.png)

**The statement.** Create a statement (*Accounting > Customers > Acquirer
Statements*), import the file or type the lines, and click *Match*. Each line
tells what was found; a line that matches no open receivable is left out and
explained, never reconciled with a difference. Click *Reconcile* to post the
lines that are matched and already paid.

![Acquirer statement after matching](../static/description/statement.png)

The file is a CSV with the columns `type`, `payment_date`, `sale_date`,
`establishment`, `reference`, `authorization`, `brand`, `installment`,
`installment_count`, `gross`, `fee`, `anticipation_fee`, `net` and
`description`. `type` is `settlement`, `chargeback` or `adjustment`; a negative
`net` is an amount the acquirer takes back.

The net amounts wait in the clearing account, one line per day, to be matched
with the bank statement.
