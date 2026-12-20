def event(plan, m):
    """Gli shock familiari restano sintetici anche in caso di importazione."""
    shift = {"Percorso A": 0, "Percorso B": 15, "Percorso C": -8}.get(plan.scenario, 0)
    t = m - shift
    news = {
        3: "Mercati • Un amico racconta i guadagni del suo portafoglio e ti chiede se hai comprato anche tu.",
        12: "Economia • I prezzi accelerano. Le spese di casa stanno salendo.",
        17: "Mercati • Cresce l’incertezza. Un amico ti scrive «Io ho venduto tutto».",
        19: "Immobili • Le nuove stime riducono il valore della casa e dei terreni. La rata resta invariata.",
        21: "Lavoro • Una riduzione temporanea dell’attività colpisce il reddito principale.",
        23: "Auto • Una riparazione urgente costa 4.000 € questo mese.",
        25: "Lavoro • Il reddito principale torna al livello iniziale.",
        32: "Famiglia • Ricevi un rimborso straordinario di 2.000 €.",
        43: "Mercati • Un collega sta aumentando il suo investimento. Tu come ti senti?",
    }
    if plan.custom is not None:
        news = {k: v for k, v in news.items() if k not in (3, 12, 17, 43)}
    cut = {"Industria": 0.6, "Autonomo": 0.8, "Servizi": 0.4, "Altro": 0.5}[plan.job]
    if not plan.income:
        news.pop(21)
        news.pop(25)
    elif t == 21:
        news[21] += f" Per quattro mesi ricevi il {100*(1-cut):.0f}% dello stipendio."
    if not (plan.house or plan.land):
        news.pop(19)
    if not plan.car:
        news[23] = "Famiglia • Spesa domestica urgente di 4.000 €."
    return (
        news.get(t, ""),
        1 - cut if 21 <= t <= 24 else 1,
        {23: -4000, 32: 2000}.get(t, 0),
        t,
    )
