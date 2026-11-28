# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import re

# Keys whose value never goes to a log: card data, documents and contact data.
DROPPED_KEYS = {
    "cvv",
    "ccv",
    "cvc",
    "securitycode",
    "security_code",
    "cardholder",
    "cardholder_name",
    "holder",
    "holdername",
    "holder_name",
    "expirationdate",
    "expiration_date",
    "exp_month",
    "exp_year",
    "expiration_month",
    "expiration_year",
    "expirationmonth",
    "expirationyear",
    "encrypted",
    "encrypted_card",
    "email",
    "identity",
    "document",
    "document_number",
    "tax_id",
    "cpf",
    "cnpj",
    "cpfcnpj",
    "phone",
    "phones",
    "phone_number",
    "address",
    "billing_address",
    "mobilephone",
    "mobile_phone",
    "postalcode",
    "postal_code",
    "zip_code",
    "birthdate",
    "birth_date",
}
# Keys kept with the last four digits only.
MASKED_KEYS = {
    "cardnumber",
    "card_number",
    "number",
    "token",
    "cardtoken",
    "card_token",
    "creditcardnumber",
    "creditcardtoken",
    "number_token",
}


def digits(value):
    """Keep the digits of a document, phone or zip code."""
    return re.sub(r"\D", "", value or "")


def redact(data):
    """Return a copy of `data` safe for the log: card, documents and contact
    data dropped or masked, at any depth."""
    if isinstance(data, dict):
        result = {}
        for key, value in data.items():
            name = str(key).lower()
            if name in DROPPED_KEYS:
                result[key] = "***"
            elif name in MASKED_KEYS and isinstance(value, str | int):
                text = str(value)
                result[key] = f"***{text[-4:]}" if len(text) > 4 else "***"
            else:
                result[key] = redact(value)
        return result
    if isinstance(data, list | tuple):
        return [redact(value) for value in data]
    return data
