from portfolio import allocate
from scenarios import month_data
from goals import funding


class Life:
    def __init__(self, p):
        self.plan = p
        self.m = 0
        self.cash, self.reserve, self.debt = p.cash, p.reserve, p.debt
        self.house, self.land, self.car = p.house, p.land, p.car
        self.assets = allocate(p.invested, p.weights)
        self.pac, self.split, self.expenses = p.pac, p.split, p.expenses
        self.unpaid = self.forced = self.paid = self.market = self.interest = (
            self.fees
        ) = 0.0
        self.flow = self.last_forced = self.last_pac = 0.0
        self.index = self.peak = 1.0
        self.news = ""
        self.history = [self.snap()]
        self.due = []

    def net(self):
        return (
            self.house
            + self.land
            + self.car
            + self.cash
            + sum(self.assets)
            - self.debt
            - self.unpaid
        )

    def snap(self):
        return dict(
            Mese=self.m,
            Netto=self.net(),
            Conto=self.cash,
            Investimenti=sum(self.assets),
            Casa=self.house,
            Terreni=self.land,
            Auto=self.car,
            Debito=self.debt,
            Scoperto=self.unpaid,
            Riserva=self.reserve,
            Spese=self.expenses,
            PAC=self.last_pac,
            Forzate=self.last_forced,
            Flusso=self.flow,
            Calo_pct=100 * (self.index / self.peak - 1),
            Notizie=self.news,
        )

    def advance(self):
        p = self.plan
        if self.m >= p.years * 12:
            raise ValueError("Percorso concluso")
        self.m += 1
        r, self.news, factor, extra = month_data(p, self.m)
        before = sum(self.assets)
        self.assets = [v * (1 + x) for v, x in zip(self.assets, r)]
        fee = sum(self.assets) * (1 - (1 - p.fee / 100) ** (1 / 12))
        self.fees += fee
        self.assets = [v * (1 - p.fee / 100) ** (1 / 12) for v in self.assets]
        self.market += sum(self.assets) - before
        if before > 1e-7:
            self.index *= sum(self.assets) / before
            self.peak = max(self.index, self.peak)
        self.house *= 1 + r[3]
        self.land *= 1 + r[4]
        self.car *= 0.88 ** (1 / 12)
        self.expenses *= 1 + r[5]
        interest = self.debt * p.rate / 1200
        self.interest += interest
        payment = (
            min(self.debt + interest, p.payment())
            if self.m < p.term
            else self.debt + interest
        )
        self.debt = max(0, self.debt + interest - payment)
        self.flow = p.income * factor + p.other - self.expenses - payment + extra
        self.cash += self.flow - self.unpaid
        self.last_forced = min(max(0, -self.cash), sum(self.assets))
        if self.last_forced:
            fraction = 1 - self.last_forced / sum(self.assets)
            self.assets = [v * fraction for v in self.assets]
            self.cash += self.last_forced
            self.forced += self.last_forced
        self.unpaid = max(0, -self.cash)
        self.cash = max(0, self.cash)
        self.last_pac = min(self.pac, max(0, self.cash - self.reserve))
        self.paid += self.last_pac
        self.cash -= self.last_pac
        self.assets = [
            x + y for x, y in zip(self.assets, allocate(self.last_pac, self.split))
        ]
        for name, cost, due, covered in funding(self):
            if due == self.m:
                self.due.append((name, due, cost - covered))
        self.history.append(self.snap())

    def act(self, kind, value=0, i=0, split=None, strict=True):
        if value < 0:
            raise ValueError("Importo negativo")
        if kind in ("Acquista", "Vendi"):
            limit = (
                max(0, self.cash - self.reserve)
                if kind == "Acquista"
                else self.assets[i]
            )
            if strict and value > limit + 1e-7:
                raise ValueError("Importo superiore al disponibile.")
            value = min(limit, value)
            delta = value if kind == "Acquista" else -value
            self.assets[i] += delta
            self.cash -= delta
        elif kind == "PAC":
            allocate(value, split)
            self.pac, self.split = value, split
        elif kind == "Spese":
            self.expenses = value
        elif kind == "Riserva":
            self.reserve = value
        self.history[-1] = self.snap()
        return value


def replay(p, logs, skip=None, until=None):
    state = Life(p)
    clipped = 0
    for m in range((until if until is not None else p.years * 12) + 1):
        if m:
            state.advance()
        for j, row in enumerate(logs):
            if j != skip and row["Mese"] == m:
                v = state.act(
                    row["Scelta"], row["Importo"], row["Indice"], row["Pesi"], False
                )
                clipped += int(v + 1e-6 < row["Importo"])
    return state, clipped
