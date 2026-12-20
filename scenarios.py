import csv, io, random, math
from events import event

HEADER = "azioni;obbligazioni;oro;casa;terreni;inflazione"


def parse_csv(raw, n):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";")
    if next(reader, []) != HEADER.split(";"):
        raise ValueError("Controlla l’intestazione CSV.")
    rows = []
    for i, line in enumerate(reader, 2):
        row = tuple(float(v.replace(",", ".")) / 100 for v in line)
        if len(row) != 6 or not all(math.isfinite(v) and -0.99 <= v <= 2 for v in row):
            raise ValueError(f"Riga {i}: servono sei variazioni tra -99 e 200%.")
        rows.append(row)
    if len(rows) < n:
        raise ValueError(f"Servono almeno {n} mesi di dati.")
    return rows[:n]


def month_data(plan, m):
    news, factor, extra, t = event(plan, m)
    if plan.custom is not None:
        rates = plan.custom[m - 1]
    else:
        rng = random.Random(plan.scenario + str(m))
        a, b, g = [
            rng.gauss(x, y) for x, y in ((0.006, 0.032), (0.002, 0.009), (0.003, 0.026))
        ]
        h, l, p = 0.0015, 0.001, 0.0017
        if 12 <= t <= 22:
            p = 0.006
        if 17 <= t <= 20:
            a, b, g = (-0.08, -0.13, -0.09, -0.065)[t - 17], -0.014, 0.019
        if t == 19:
            h, l = -0.15, -0.12
        if 26 <= t <= 33:
            a += 0.028
        if t > 50 and t % 65 in (5, 6):
            a, b = -0.11, -0.018
            if t % 65 == 5:
                news = "Mercati • Nuova fase di vendite sui mercati."
        rates = (a, b, g, h, l, p)
    if not news and abs(rates[0]) >= 0.08:
        news = f"Mercati • Azioni {rates[0]:+.1%} questo mese."
    return rates, news, factor, extra
