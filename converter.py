import requests

FRANKFURTER_BASE_URL = "https://api.frankfurter.dev/v1"


def get_supported_currencies():
    """
    Fetch supported currencies from Frankfurter.
    """
    url = f"{FRANKFURTER_BASE_URL}/currencies"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()


def convert_currency(amount: float, from_currency: str, to_currency: str):
    """
    Convert currency using Frankfurter latest rates.
    """
    from_currency = from_currency.upper().strip()
    to_currency = to_currency.upper().strip()

    if from_currency == to_currency:
        return {
            "amount": amount,
            "from": from_currency,
            "to": to_currency,
            "converted_amount": round(amount, 2),
            "rate": 1.0,
            "date": "same-currency"
        }

    url = f"{FRANKFURTER_BASE_URL}/latest"
    params = {
        "base": from_currency,
        "symbols": to_currency
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    rates = data.get("rates", {})
    if to_currency not in rates:
        raise ValueError(f"Conversion rate not found for {from_currency} -> {to_currency}")

    rate = rates[to_currency]
    converted_amount = amount * rate

    return {
        "amount": amount,
        "from": from_currency,
        "to": to_currency,
        "converted_amount": round(converted_amount, 4),
        "rate": rate,
        "date": data.get("date", "unknown")
    }