"""How badly a singer sings. Days waited decides, and nothing else (rule R5)."""


def cents_off(days, seat=0):
    """Cents away from the true note. Even seats go sharp, odd seats go flat."""
    if days < 0:
        raise ValueError("days cannot be negative")
    if days < 7:
        size = 0
    elif days < 30:
        size = 25
    elif days < 90:
        size = 50
    else:
        size = 90
    return -size if seat % 2 else size
