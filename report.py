from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from portfolio import eur
from goals import funding
from behavior import observations


def pdf(a, b, logs, studio):
    stream = BytesIO()
    c = Canvas(stream, pagesize=A4)
    c.setTitle("RiskLab | Colloquio patrimoniale")
    dark, teal, gray = "#133548", "#00796F", "#506578"
    p = a.plan

    def text(x, y, t, size=11, bold=False, color=dark):
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.setFillColor(color)
        c.drawString(x, y, str(t))

    def para(y, t):
        for line in simpleSplit(t, "Helvetica", 11, 480):
            text(48, y, line)
            y -= 16
        return y - 12

    def page(n, title):
        if n > 1:
            c.showPage()
        text(48, 790, "RiskLab    /    3.0", 15, True, teal)
        text(255, 790, studio[:36], 10, True)
        text(510, 790, f"0{n} / 04", 10)
        text(48, 728, title, 25, True)
        text(
            48,
            699,
            f"{p.scenario}    /    {a.m} mesi    /    Importi nominali in euro",
            11,
            False,
            gray,
        )
        c.setStrokeColor("#BCD5D3")
        c.line(48, 675, 547, 675)
        c.line(48, 73, 547, 73)
        text(
            48,
            49,
            "Simulazione educativa  /  Dati dimostrativi  /  Nessuna raccomandazione o validazione MiFID",
            10,
            False,
            gray,
        )

    def row(y, key, v, w):
        text(48, y, key, 11, True)
        text(298, y, v)
        text(430, y, w, 11, True, teal)
        c.line(48, y - 11, 547, y - 11)

    page(1, "Il patrimonio familiare")
    row(640, "Componente", "Inizio", "Fine")
    for j, k in enumerate(
        (
            "Casa",
            "Terreni",
            "Auto",
            "Conto",
            "Investimenti",
            "Debito",
            "Scoperto",
            "Netto",
        )
    ):
        row(598 - 40 * j, k, eur(a.history[0][k]), eur(a.snap()[k]))
    text(48, 256, "Bilancio iniziale mensile", 15, True)
    y = para(
        225,
        f"Settore: {p.job}. Entrate {eur(p.income+p.other)}, spese {eur(p.expenses)}, rata {eur(p.payment())}. PAC previsto {eur(p.pac)}. Riserva {eur(p.reserve)}.",
    )
    para(
        y,
        f"Interessi complessivi {eur(a.interest)}. Costi di gestione {eur(a.fees)}. Le spese rimaste scoperte riducono il patrimonio netto.",
    )
    page(2, "Obiettivi e disponibilità")
    y = para(
        638,
        "La riserva e le spese scoperte sono escluse. Le risorse finanziarie sono assegnate una sola volta in ordine di priorità. Gli obiettivi sono verifiche di copertura, senza prelievo.",
    )
    row(y - 14, "Obiettivo / mese", "Richiesto", "Coperto oggi")
    for j, (name, cost, m, v) in enumerate(funding(a)):
        row(y - 60 - 45 * j, f"{name[:20]} / {m}", eur(cost), eur(v))
    text(48, 350, "Alla scadenza", 16, True)
    for j, (name, m, gap) in enumerate(a.due):
        text(
            48,
            310 - 37 * j,
            f"Mese {m}    /    {name[:25]}    /    Mancavano {eur(gap)}",
        )
    para(
        145,
        f"Saldo minimo del conto a fine mese: {eur(min(h['Conto'] for h in a.history[1:]))}. Quali impegni sarebbe stato possibile rimandare?",
    )
    page(3, "Le decisioni nel tempo")
    y = 640
    for t in observations(a, logs):
        y = para(y, t)
    text(48, 445, "Ultime otto registrazioni", 15, True)
    for j, e in enumerate(logs[-8:]):
        text(
            48,
            410 - 33 * j,
            f"Mese {e['Mese']}    /    {e['Scelta']} {e['Strumento']}    /    {eur(e['Importo']) if e['Scelta'] in ('PAC','Riserva','Spese','Vendi','Acquista') else e['Priorità']}",
        )
    para(
        126,
        "Registro completo nel CSV. Il calo dal picco è calcolato sui rendimenti degli investimenti al netto dei costi, escludendo versamenti e prelievi.",
    )
    page(4, "Confronto e colloquio")
    row(633, "Risultato", "Con scelte", "Piano iniziale")
    for j, (k, x, z) in enumerate(
        [
            ("Patrimonio netto", a.net(), b.net()),
            ("Versamenti PAC", a.paid, b.paid),
            ("Risultato investimenti", a.market, b.market),
            ("Spese scoperte", a.unpaid, b.unpaid),
        ]
    ):
        row(590 - 38 * j, k, eur(x), eur(z))
    y = para(
        416,
        "Il piano iniziale attraversa gli stessi eventi senza decisioni volontarie. Le differenze possono derivare anche dalle spese. Il confronto non indica quale strategia sia migliore.",
    )
    text(48, y - 20, "Domande per il prossimo incontro", 16, True)
    for j, t in enumerate(
        [
            "Che cosa ha pesato di più sulle scelte durante la crisi?",
            "Quale obiettivo vorresti proteggere per primo?",
            "Quando desideri essere contattato dal consulente?",
        ]
    ):
        text(48, y - 58 - 75 * j, t)
        c.line(48, y - 94 - 75 * j, 547, y - 94 - 75 * j)
    c.save()
    return stream.getvalue()
