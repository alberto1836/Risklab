import time
import streamlit as st
import plotly.graph_objects as go
from portfolio import ASSETS, Plan, eur
from simulation import Life, replay
from scenarios import HEADER, parse_csv
from goals import funding
from behavior import record, observations, export
from report import pdf

st.set_page_config(
    page_title="RiskLab • Vita finanziaria", page_icon="◒", layout="wide"
)
s = st.session_state
s.setdefault("phase", "start")
st.markdown(
    """<style>
.stApp{background:#f4f7f8;color:#123445}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1220px;padding-top:3rem;padding-bottom:3rem}
[data-testid="stMetric"]{background:white;border:1px solid #dfe9eb;border-radius:16px;padding:14px 18px}
[data-testid="stMetricValue"]{font-size:clamp(1.05rem,2vw,1.8rem);font-weight:650}
h1,h2,h3{letter-spacing:-.035em;color:#103548}
.hero{background:linear-gradient(112deg,#0d3043,#125665);color:white;padding:28px 32px;border-radius:20px;margin-bottom:12px}
.hero strong{display:block;font-size:clamp(24px,3vw,38px);letter-spacing:-1px;line-height:1.2;margin:12px 0}
.over{font-size:12px;font-weight:700;letter-spacing:2px;color:#88e6cf}
div.stButton>button[kind="primary"]{background:#00776c;border-color:#00776c}
[data-testid="stVerticalBlockBorderWrapper"]{background:white}
@media (prefers-color-scheme:dark){
.stApp{background:#102637;color:#edf6f6}
[data-testid="stMetric"],[data-testid="stVerticalBlockBorderWrapper"]{background:#193749;border-color:#416478}
h1,h2,h3{color:#edf6f6}
}
</style>""",
    unsafe_allow_html=True,
)


def reset():
    s.clear()
    st.rerun()


def begin(p):
    s.life = Life(p)
    s.logs = []
    s.phase = "run"
    s.play = False
    s.entered = time.monotonic()
    s.revision = 0
    s.pause_news = True
    st.rerun()


def num(col, label, v, lo=0, hi=100000000):
    return col.number_input(label, lo, hi, v, step=1 if hi <= 1000 else 100)


def mix(label, x, y):
    a, b, c = st.columns(3)
    u = num(a, label + " · Azioni %", x, 0, 100)
    v = num(b, label + " · Obbligazioni %", y, 0, 100)
    c.metric(label + " · Oro", f"{100-u-v}%")
    return u, v, 100 - u - v


def setup():
    st.markdown(
        """<div class="hero"><span class="over">LABORATORIO PATRIMONIALE</span><strong>Come reagiresti a una crisi?</strong>
    Metti alla prova il bilancio di una famiglia tra oscillazioni dei mercati, imprevisti e progetti di vita.</div>""",
        unsafe_allow_html=True,
    )
    l, r = st.columns([1, 2])
    if l.button("▶   Prova la famiglia demo", type="primary", width="stretch"):
        begin(Plan())
    r.caption(
        "5 anni  ·  50.000 € investiti  ·  25.000 € sul conto  ·  2 obiettivi  ·  Percorso A"
    )
    st.subheader("Oppure crea il tuo scenario")
    years = st.radio("Durata in anni", [5, 10, 20], horizontal=True)
    with st.expander("01    /    Famiglia, patrimonio e mutuo", expanded=True):
        a, b, c = st.columns(3)
        job = a.selectbox(
            "Settore del reddito principale",
            ["Industria", "Autonomo", "Servizi", "Altro"],
        )
        income = num(b, "Reddito netto mensile (€)", 2700)
        other = num(c, "Altre entrate mensili (€)", 600)
        exp = num(a, "Spese mensili senza rata (€)", 1900)
        cash = num(b, "Saldo del conto (€)", 25000)
        reserve = num(c, "Riserva compresa nel conto (€)", 15000)
        home = num(a, "Casa (€)", 220000)
        land = num(b, "Altri immobili e terreni (€)", 40000)
        car = num(c, "Auto (€)", 18000)
        debt = num(a, "Debito residuo (€)", 90000)
        rate = b.number_input("Tasso fisso annuo %", 0.0, 30.0, 3.0, 0.1)
        term = num(c, "Mesi residui", 180, 1, 600)
    with st.expander("02    /    Investimenti e piano di accumulo"):
        a, b, c = st.columns(3)
        inv = num(a, "Capitale già investito (€)", 50000)
        pac = num(b, "PAC mensile (€)", 400)
        fee = c.number_input("Costo annuo %", 0.0, 10.0, 0.5, 0.1)
        weights = mix("Portafoglio", 70, 20)
        split = mix("PAC", 60, 30)
        st.caption(
            "L’oro copre il peso residuo. Il PAC utilizza solo liquidità oltre la riserva."
        )
    with st.expander("03    /    Obiettivi in ordine di priorità"):
        st.caption(
            "Imposta scadenze entro il percorso. La copertura viene verificata senza prelevare il capitale."
        )
        goals = []
        for j, (name, cost, month) in enumerate(
            [
                ("Anticipo casa", 60000, 36),
                ("Studio", 30000, 60),
                ("Viaggio", 0, 48),
                ("Auto", 0, 60),
            ],
            1,
        ):
            a, b, c = st.columns(3)
            title = a.text_input(f"Priorità {j}", name, max_chars=25)
            amount = num(b, f"Importo {j} (€) · 0 per escludere", cost)
            due = num(c, f"Scadenza {j} in mesi", month, 1, years * 12)
            if amount:
                goals.append((title.strip() or f"Obiettivo {j}", amount, due))
    with st.expander("04    /    Aspettative e scenario"):
        risk = st.radio(
            "Tolleranza dichiarata · da 1 (bassa) a 5 (alta)",
            [1, 2, 3, 4, 5],
            horizontal=True,
            index=None,
        )
        guess = st.radio(
            "Cosa pensi di fare se gli investimenti perdono il 25%?",
            ["Vendere", "Attendere", "Comprare", "Chiedere un confronto"],
            index=None,
        )
        scenario = st.selectbox(
            "Sequenza di eventi",
            ["Percorso A", "Percorso B", "Percorso C", "Mercati da CSV"],
        )
        raw = None
        if scenario == "Mercati da CSV":
            st.code(HEADER)
            st.caption(
                "Variazioni mensili percentuali in ordine cronologico, ad esempio -2,5 per un calo del 2,5%. Gli eventi familiari restano sintetici."
            )
            raw = st.file_uploader("CSV UTF-8", type="csv")
    p = Plan(
        years,
        job,
        income,
        other,
        exp,
        home,
        land,
        car,
        cash,
        reserve,
        inv,
        weights,
        pac,
        split,
        debt,
        rate,
        term,
        fee,
        risk,
        guess or "Non indicata",
        goals,
        scenario,
    )
    st.write(
        f"Rata stimata **{eur(p.payment())}** · Margine mensile prima del PAC **{eur(income+other-exp-p.payment())}**"
    )
    if st.button("Avvia il percorso personalizzato", type="primary"):
        try:
            if min(weights + split) < 0:
                raise ValueError("Azioni e obbligazioni insieme superano il 100%.")
            if scenario == "Mercati da CSV":
                if not raw:
                    raise ValueError("Seleziona un CSV.")
                p.custom = parse_csv(raw.getvalue(), years * 12)
            begin(p)
        except (ValueError, UnicodeError) as err:
            st.error(str(err))


def graph(a, b=None):
    f = go.Figure()

    def trace(state, key, label, color, dash="solid"):
        f.add_scatter(
            x=list(range(state.m + 1)),
            y=[h[key] for h in state.history],
            name=label,
            mode="lines" if state.m else "markers",
            line=dict(width=2.7, color=color, dash=dash),
            hovertemplate="%{y:,.0f} €<extra>%{fullData.name}</extra>",
        )

    trace(a, "Netto", "Patrimonio netto", "#008575")
    if b:
        trace(b, "Netto", "Piano iniziale", "#bf7a36", "dot")
    else:
        trace(a, "Investimenti", "Investimenti", "#3468ad")
        trace(a, "Conto", "Conto", "#bd7627")
    f.update_layout(
        height=282,
        margin=dict(l=0, r=8, t=8, b=0),
        hovermode="x unified",
        separators=",.",
        legend=dict(orientation="h", y=-0.22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Mese", range=[0, max(6, a.m)], gridcolor="#e0e8ed"),
        yaxis=dict(gridcolor="#e0e8ed", tickformat=",.0f"),
    )
    st.plotly_chart(f, width="stretch", config={"displayModeBar": False}, theme=None)


def goals(a):
    st.markdown("#### Obiettivi")
    for title, cost, m, amount in funding(a):
        st.progress(
            min(1.0, amount / cost), text=f"{title} · mese {m} · {amount/cost:.0%}"
        )
        st.caption(f"{eur(amount)} su {eur(cost)} · mancano {eur(cost-amount)}")
    if not a.plan.goals:
        st.caption("Nessun obiettivo impostato.")
    st.caption(
        "Riserva esclusa. Copertura attuale in ordine di priorità, senza prelievi."
    )


def tick():
    a = s.life
    a.advance()
    s.entered = time.monotonic()
    if a.m == a.plan.years * 12:
        s.play = False
        s.phase = "report"
        st.rerun()
    if a.last_forced or a.unpaid or (s.pause_news and a.news):
        s.play = False


def decision(a):
    st.markdown("#### La tua scelta")
    st.caption(
        "Puoi anche proseguire senza registrare nulla. Ogni scelta ha effetto dal saldo attuale."
    )
    kind = st.radio(
        "Operazione",
        ["Osserva", "Acquista", "Vendi", "PAC", "Riserva", "Spese", "Confronto"],
        index=None,
        horizontal=True,
        key=f"k{s.revision}_{a.m}",
    )
    if not kind:
        return
    i = 0
    v = 0
    split = None
    if kind in ("Acquista", "Vendi"):
        i = st.selectbox("Strumento", range(3), format_func=lambda x: ASSETS[x])
        limit = max(0, a.cash - a.reserve) if kind == "Acquista" else a.assets[i]
        st.caption(
            f"Disponibile {eur(limit)} · acquisti dal conto, vendite accreditate sul conto."
        )
        v = st.number_input("Importo (€)", min_value=0.0, value=0.0, step=100.0)
        if st.checkbox("Usa tutto il disponibile"):
            v = limit
    if kind == "PAC":
        v = num(st, "Nuovo PAC mensile (€) · 0 per sospendere", int(a.pac))
        split = mix("Nuovo PAC", *a.split[:2])
    if kind == "Spese":
        v = num(st, "Nuove spese mensili senza rata (€)", round(a.expenses))
    if kind == "Riserva":
        st.caption(
            "Sposta liquidità tra la quota libera e quella riservata del conto. Le emergenze possono consumare anche la riserva."
        )
        v = num(st, "Nuova riserva desiderata (€)", round(a.reserve))
    if kind == "Confronto":
        st.info(
            "La richiesta sarà riportata nel registro. Nessun messaggio verrà inviato."
        )
    a1, a2 = st.columns(2)
    emo = a1.selectbox(
        "Preoccupazione da 0 a 10", range(11), index=None, placeholder="Facoltativo"
    )
    focus = a2.selectbox(
        "Tema principale",
        [
            "Casa e terreni",
            "Auto",
            "Conto",
            "Investimenti",
            "Lavoro",
            "Debiti",
            "Obiettivi",
            "Altro",
        ],
        index=None,
        placeholder="Facoltativo",
    )
    note = st.text_input(
        "Motivazione facoltativa · evita dati personali", max_chars=200
    )
    if st.button("Registra scelta", type="primary"):
        try:
            if kind in ("Acquista", "Vendi") and not v:
                raise ValueError("Indica un importo positivo.")
            record(s, kind, v, i, split, emo, focus or "", note)
            s.revision += 1
            st.rerun()
        except ValueError as err:
            st.error(str(err))


def dashboard():
    a = s.life
    c, d, e, f = st.columns([1, 1, 1, 1.4])
    if c.button("Pausa" if s.play else "▶  Avvia", type="primary", width="stretch"):
        s.play = not s.play
        s.clock = time.monotonic()
        st.rerun()
    if d.button("+1 mese", disabled=s.play, width="stretch"):
        tick()
        st.rerun()
    if e.button(
        "+12 mesi",
        disabled=s.play,
        width="stretch",
        help="Salta gli avvisi, fermati in caso di deficit.",
    ):
        for _ in range(12):
            tick()
            if a.unpaid or a.last_forced:
                break
        st.rerun()
    speed = f.selectbox(
        "Secondi per mese",
        [0.5, 1, 2, 4],
        index=1,
        format_func=lambda x: f"{x} s / mese",
        label_visibility="collapsed",
    )
    st.checkbox("Pausa sulle notizie", key="pause_news")

    @st.fragment(run_every=speed if s.play else None)
    def live():
        if s.play and time.monotonic() - s.clock >= speed * 0.85:
            s.clock = time.monotonic()
            tick()
            if not s.play:
                st.rerun()
        st.progress(
            a.m / (a.plan.years * 12),
            text=f"Mese {a.m} di {a.plan.years*12}    ·    "
            + ("In corso · metti in pausa per decidere" if s.play else "In pausa"),
        )
        if a.news:
            st.info(a.news)
        if a.unpaid:
            st.error(
                f"Spese scoperte {eur(a.unpaid)}. Restano da pagare con le entrate future."
            )
        if a.last_forced:
            st.warning(f"Vendita automatica per spese {eur(a.last_forced)}")
        if a.cash < a.reserve:
            st.warning(f"Conto sotto la riserva desiderata di {eur(a.reserve-a.cash)}.")
        c, d, e, f = st.columns(4)
        c.metric("Patrimonio netto", eur(a.net()), eur(a.net() - a.history[0]["Netto"]))
        d.metric("Conto", eur(a.cash))
        e.metric("Investimenti", eur(sum(a.assets)))
        f.metric(
            "Calo dal picco",
            f"{a.snap()['Calo_pct']:.1f}%",
            help="Rendimento cumulato dal massimo, senza versamenti e prelievi.",
        )
        l, r = st.columns([1.9, 1])
        with l:
            graph(a)
        with r:
            goals(a)
        with st.expander("Composizione, flussi e notizie"):
            if not s.play:
                one, two = st.columns(2)
                with one:
                    st.markdown("**Attività lorde**")
                    pie = go.Figure(
                        go.Pie(
                            labels=["Casa", "Terreni", "Auto", "Conto", *ASSETS],
                            values=[a.house, a.land, a.car, a.cash, *a.assets],
                            hole=0.62,
                            marker_colors=[
                                "#135064",
                                "#368885",
                                "#83bfac",
                                "#ce9039",
                                "#4269a1",
                                "#849fcd",
                                "#e2bf6a",
                            ],
                            textinfo="none",
                            hovertemplate="%{label} · %{value:,.0f} €<extra></extra>",
                        )
                    )
                    pie.update_layout(
                        height=235, margin=dict(l=4, r=4, t=4, b=4), separators=",."
                    )
                    st.plotly_chart(
                        pie, width="stretch", config={"displayModeBar": False}
                    )
                with two:
                    st.markdown("**Solo investimenti · saldo in euro**")
                    st.line_chart(
                        [h["Investimenti"] for h in a.history],
                        height=235,
                        color="#00776C",
                    )

            st.write(
                f"Casa {eur(a.house)} · Terreni {eur(a.land)} · Auto {eur(a.car)} · Debito {eur(a.debt)}"
            )
            st.write("  ·  ".join(f"{k} {eur(v)}" for k, v in zip(ASSETS, a.assets)))
            st.write(
                f"Flusso del mese prima del PAC {eur(a.flow)} · Spese ordinarie {eur(a.expenses)} · PAC eseguito {eur(a.last_pac)} su {eur(a.pac)} · Riserva {eur(a.reserve)}"
            )
            for h in reversed(a.history):
                if h["Notizie"]:
                    st.write(f"Mese {h['Mese']} · {h['Notizie']}")

    live()
    if not s.play:
        if s.logs:
            st.caption(
                f"Ultima registrazione · mese {s.logs[-1]['Mese']} · {s.logs[-1]['Scelta']} · {eur(s.logs[-1]['Importo'])}"
            )
        decision(a)
        if a.m and st.button("Concludi ora e apri il report"):
            s.phase = "report"
            st.rerun()


def report():
    a = s.life
    b, _ = replay(a.plan, [], until=a.m)
    st.subheader(f"Colloquio finale  /  mese {a.m}")
    c, d, e = st.columns(3)
    c.metric("Patrimonio netto", eur(a.net()))
    d.metric("Piano senza interventi", eur(b.net()))
    e.metric("Differenza", eur(a.net() - b.net()))
    graph(a, b)
    st.caption(
        "Stessi eventi e PAC iniziale per il confronto. Modificare le spese incide sul patrimonio. La differenza non misura l’abilità di investimento."
    )
    c, d = st.columns([1.6, 1])
    with c:
        st.markdown("#### Cosa è successo")
        for t in observations(a, s.logs):
            st.write(t)
        st.write(
            f"PAC versato {eur(a.paid)} · Risultato investimenti al netto dei costi {eur(a.market)} · Spese scoperte residue {eur(a.unpaid)}"
        )
    with d:
        goals(a)
        for title, m, gap in a.due:
            st.write(f"{title} · al mese {m} mancavano {eur(gap)}")
    options = [
        j for j, x in enumerate(s.logs) if x["Scelta"] not in ("Confronto", "Osserva")
    ]
    if options:
        st.subheader("E se avessi scelto diversamente?")
        k = st.selectbox(
            "Riprova senza una singola operazione",
            options,
            format_func=lambda j: f"{j+1} · mese {s.logs[j]['Mese']} · {s.logs[j]['Scelta']} {s.logs[j]['Strumento']} · {eur(s.logs[j]['Importo'])}",
        )
        alt, clipped = replay(a.plan, s.logs, k, a.m)
        st.info(
            f"Senza questa operazione il patrimonio sarebbe {eur(alt.net())}. Differenza rispetto al risultato effettivo {eur(alt.net()-a.net())}. Operazioni successive limitate dalla disponibilità: {clipped}."
        )
    if s.logs:
        with st.expander("Registro delle scelte"):
            st.dataframe(
                [
                    {k: v for k, v in x.items() if k not in ("Indice", "Pesi")}
                    for x in s.logs
                ],
                hide_index=True,
            )
    studio = st.text_input(
        "Intestazione PDF", value="Studio dimostrativo", max_chars=36
    )
    c, d, e = st.columns(3)
    c.download_button(
        "Report PDF", pdf(a, b, s.logs, studio), "RiskLab.pdf", "application/pdf"
    )
    d.download_button("Serie mensile CSV", export(a.history), "Mesi.csv", "text/csv")
    if s.logs:
        e.download_button("Decisioni CSV", export(s.logs), "Scelte.csv", "text/csv")
    if st.button("Nuova simulazione", type="primary"):
        reset()


left, right = st.columns([5, 1])
left.markdown("### ◒  RiskLab    ·    3.0")
if s.phase != "start" and right.button("Ricomincia"):
    reset()
st.caption(
    "DEMO EDUCATIVA  /  Usa dati fittizi. Eventi simulati, nessuna consulenza o valutazione MiFID. Scelte e tempi restano nella sessione fino al reset o al download."
)
if s.phase == "start":
    setup()
elif s.phase == "run":
    dashboard()
else:
    report()
