import csv, io, time
from portfolio import ASSETS, eur


def record(s, kind, value=0, i=0, split=None, emotion=None, focus="", note=""):
    a = s.life
    before = a.snap()
    actual = a.act(kind, value, i, split)
    s.logs.append(
        dict(
            Mese=a.m,
            Scelta=kind,
            Importo=actual,
            Indice=i,
            Pesi=split,
            Strumento=ASSETS[i] if kind in ("Acquista", "Vendi") else "",
            Preoccupazione=emotion,
            Priorità=focus,
            Nota=note,
            Secondi=round(time.monotonic() - s.entered, 1),
            Conto_prima=before["Conto"],
            Investito_prima=before["Investimenti"],
            Calo_pct=before["Calo_pct"],
            Evento=a.news,
        )
    )


def observations(a, logs):
    rated = [e for e in logs if e["Preoccupazione"] is not None]
    sells = [e for e in logs if e["Scelta"] == "Vendi" and e["Importo"] > 0]
    out = [
        f"Tolleranza dichiarata: {a.plan.risk or 'n.d.'}/5. Reazione prevista al -25%: {a.plan.expected}."
    ]
    if rated:
        e = max(rated, key=lambda x: x["Preoccupazione"])
        out.append(
            f"Preoccupazione massima {e['Preoccupazione']}/10 al mese {e['Mese']}. Tema indicato: {e['Priorità'] or 'nessuno'}."
        )
    else:
        out.append("Nessuna valutazione emotiva registrata.")
    if sells:
        e = sells[0]
        out.append(
            f"Prima vendita volontaria al mese {e['Mese']}: {eur(e['Importo'])}. Calo del portafoglio dal picco: {e['Calo_pct']:.1f}%."
        )
    else:
        out.append("Nessuna vendita volontaria registrata.")
    out.append(
        f"Vendite automatiche per spese: {eur(a.forced)}. Mesi sotto riserva: {sum(h['Conto']<h['Riserva'] for h in a.history[1:])}."
    )
    return out


def export(rows):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(rows[0].keys())

    def safe(v):
        if isinstance(v, float):
            return f"{v:.4f}".replace(".", ",")
        if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + v
        return v

    for r in rows:
        w.writerow([safe(v) for v in r.values()])
    return buf.getvalue().encode("utf-8-sig")
