USD_TO_INR = 83.0


def usd_to_inr(value):
    if value is None:
        return None
    return round(float(value) * USD_TO_INR, 2)
