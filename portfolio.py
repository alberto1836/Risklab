"""Valori nominali in euro. Le percentuali di configurazione sono in punti percentuali."""

from dataclasses import dataclass, field

ASSETS = ("Azioni", "Obbligazioni", "Oro")


@dataclass
class Plan:
    years: int = 5
    job: str = "Industria"
    income: float = 2700
    other: float = 600
    expenses: float = 1900
    house: float = 220000
    land: float = 40000
    car: float = 18000
    cash: float = 25000
    reserve: float = 15000
    invested: float = 50000
    weights: tuple = (70, 20, 10)
    pac: float = 400
    split: tuple = (60, 30, 10)
    debt: float = 90000
    rate: float = 3
    term: int = 180
    fee: float = 0.5
    risk: int | None = None
    expected: str = "Non indicato"
    goals: list = field(
        default_factory=lambda: [("Anticipo casa", 60000, 36), ("Studio", 30000, 60)]
    )
    scenario: str = "Percorso A"
    custom: list | None = None

    def payment(self):
        r = self.rate / 1200
        return (
            self.debt * r / (1 - (1 + r) ** -self.term) if r else self.debt / self.term
        )


def allocate(amount, weights):
    if len(weights) != 3 or min(weights) < 0 or sum(weights) != 100:
        raise ValueError("La somma dei pesi deve essere 100%.")
    return [amount * w / 100 for w in weights]


def eur(n):
    return f"{round(n):,}".replace(",", ".") + " €"
