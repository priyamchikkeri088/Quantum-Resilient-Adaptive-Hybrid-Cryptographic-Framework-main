def select_algorithm(risk_level):

    if risk_level == "low":
        return "AES"

    elif risk_level == "medium":
        return "RSA-3072 + AES-256"

    elif risk_level == "high":
        return "KYBER + AES"

    else:
        return "AES"