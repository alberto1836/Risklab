import streamlit as st
import pandas as pd
import random, copy
st.set_page_config(page_title="RiskLab", page_icon="📊", layout="wide")
st.title("RiskLab | Simulatore di vita finanziaria")
st.caption("Prototipo 2.0 • Supporto educativo al dialogo tra cliente e consulente")
st.info("Usa dati fittizi. Scenari sintetici, non previsioni. Non è un test MiFID validato né una raccomandazione di investimento.")
def eur(x): return f"{x:,.0f} €".replace(",", ".")
labels={"home":"Casa","land":"Altri immobili e terreni","car":"Auto","cash":"Liquidità","stocks":"Azioni","bonds":"Obbligazioni","gold":"Oro","debt":"Debiti"}
def net(a): return sum(a[k] for k in a if k!="debt")-a["debt"]
def inv(a): return sum(a[k] for k in ("stocks","bonds","gold"))
def liquid(a): return a["cash"]+inv(a)
events=[
("Crescita economica","Mercati in crescita e occupazione stabile.", .12,.02,.03,.03,.02,0,0),
("Recessione","Calo simultaneo di mercati e immobili; tre mesi di reddito perso.",-.30,-.04,.08,-.15,-.12,3,0),
("Spesa imprevista","Una riparazione urgente richiede 4.000 €.",-.05,.01,.02,0,0,0,4000),
("Ripresa","I mercati recuperano parte delle perdite.",.22,.03,-.02,.04,.03,0,0),
("Inflazione","Le spese aumentano del 10% per questo semestre.",-.08,-.06,.10,-.03,-.02,0,0),
("Nuova opportunità","Mercati positivi e un premio straordinario di 2.000 €.",.15,.02,.01,.02,.02,0,-2000)]
def step(a,e,cfg,contribute):
    a=copy.deepcopy(a)
    name,desc,rs,rb,rg,rh,rl,lost,extra=e
    for k,r in zip(("stocks","bonds","gold","home","land","car"),(rs,rb,rg,rh,rl,-.06)):
        a[k]*=1+r
    a["cash"]+=cfg["income"]*(6-lost)-cfg["expenses"]*6*(1.1 if name=="Inflazione" else 1)-extra
    repayment=min(a["debt"],cfg["principal"]*6)
    a["cash"]-=repayment; a["debt"]-=repayment
    if contribute:
        amount=min(max(0,a["cash"]-cfg["reserve"]),cfg["pac"]*6)
        a["cash"]-=amount; a["stocks"]+=amount
    # Cover shortfalls from liquid investments, then record residual borrowing.
    forced=0
    if a["cash"]<0:
        forced=min(-a["cash"],inv(a))
        if inv(a)>0:
            factor=1-forced/inv(a)
            for k in ("stocks","bonds","gold"): a[k]*=factor
        a["cash"]+=forced
        if a["cash"]<0: a["debt"]-=a["cash"]; a["cash"]=0
    return a,forced
def apply(a,choice,cfg):
    if choice=="Riduci azioni del 50%":
        v=a["stocks"]/2; a["stocks"]-=v; a["cash"]+=v
    elif choice=="Liquida gli investimenti":
        a["cash"]+=inv(a)
        for k in ("stocks","bonds","gold"): a[k]=0
    elif choice=="Investi liquidità eccedente":
        v=max(0,a["cash"]-cfg["reserve"])/2; a["cash"]-=v; a["stocks"]+=v
def advance():
    s=st.session_state
    e=s.events[s.idx]
    s.a,s.forced=step(s.a,e,s.cfg,s.contribute)
    s.base,_=step(s.base,e,s.cfg,True)
    s.history.append({"Mese":(s.idx+1)*6,"Patrimonio netto":net(s.a),"Senza interventi":net(s.base),"Liquidità":s.a["cash"],"Investimenti":inv(s.a)})
if "phase" not in st.session_state: st.session_state.phase="setup"
s=st.session_state
if s.phase=="setup":
    st.header("1. Fotografia patrimoniale")
    with st.form("setup"):
        c,d=st.columns(2)
        defaults=[220000,40000,18000,25000,35000,10000,5000,90000]
        a={}
        for i,(k,label) in enumerate(labels.items()):
            a[k]=(c if i%2==0 else d).number_input(label+" (€)",min_value=0,value=defaults[i],step=1000,key="asset_"+k)
        st.subheader("Bilancio mensile")
        c,d=st.columns(2)
        income=c.number_input("Reddito netto familiare",min_value=0,value=2500,step=100)
        expenses=d.number_input("Spese incluse rate interessi, escluse quote capitale",min_value=0,value=1600,step=100)
        principal=c.number_input("Quota capitale debiti mensile",min_value=0,value=400,step=50)
        pac=d.number_input("Investimento mensile in azioni",min_value=0,value=300,step=50)
        reserve=c.number_input("Riserva minima desiderata",min_value=0,value=15000,step=1000)
        risk=d.slider("Tolleranza al rischio dichiarata",1,5,3)
        goal=st.text_input("Obiettivo personale",value="Acquisto casa / pensione")
        target=st.number_input("Capitale finanziario desiderato per l’obiettivo",min_value=1,value=100000,step=1000)
        start=st.form_submit_button("Inizia simulazione",type="primary")
    if start:
        s.a=copy.deepcopy(a); s.base=copy.deepcopy(a); s.initial=copy.deepcopy(a)
        s.cfg=dict(income=income,expenses=expenses,principal=principal,pac=pac,reserve=reserve,risk=risk,goal=goal,target=target)
        s.events=random.sample(events,len(events)); s.idx=0; s.logs=[]; s.contribute=True
        s.history=[{"Mese":0,"Patrimonio netto":net(a),"Senza interventi":net(a),"Liquidità":a["cash"],"Investimenti":inv(a)}]
        s.phase="run"; advance(); st.rerun()
elif s.phase=="run":
    e=s.events[s.idx]; a=s.a; cfg=s.cfg
    st.progress((s.idx+1)/6,text=f"Mese {(s.idx+1)*6} di 36")
    st.header(e[0]); st.write(e[1])
    c,d,f=st.columns(3)
    c.metric("Patrimonio netto",eur(net(a)),eur(net(a)-net(s.initial)))
    d.metric("Liquidità",eur(a["cash"]),eur(a["cash"]-s.initial["cash"]))
    f.metric("Investimenti",eur(inv(a)),eur(inv(a)-inv(s.initial)))
    st.line_chart(pd.DataFrame(s.history).set_index("Mese")[["Patrimonio netto","Liquidità","Investimenti"]])
    st.dataframe(pd.DataFrame([{"Bene":labels[k],"Iniziale":eur(s.initial[k]),"Attuale":eur(a[k]),"Variazione":eur(a[k]-s.initial[k])} for k in labels]),hide_index=True,use_container_width=True)
    st.write(f"Obiettivo: {cfg['goal']} — risorse finanziarie {eur(liquid(a))} su {eur(cfg['target'])} (prima di eventuali altri impegni).")
    st.progress(min(1,liquid(a)/cfg["target"]))
    if s.forced: st.warning("Vendita automatica per coprire spese: "+eur(s.forced))
    if a["cash"]<cfg["reserve"]: st.warning("Liquidità inferiore alla riserva desiderata.")
    with st.form("decision"+str(s.idx)):
        emotion=st.slider("Quanto ti senti preoccupato?",0,10,5)
        impact=st.radio("Quale aspetto ti preoccupa maggiormente?",["Investimenti","Casa e terreni","Liquidità","Reddito e lavoro","Debiti","Nessuno"])
        choice=st.radio("Come reagisci?",["Mantieni la strategia","Riduci azioni del 50%","Liquida gli investimenti","Investi liquidità eccedente","Chiedi un confronto al consulente"])
        pac_on=st.checkbox("Continua i versamenti mensili",value=s.contribute)
        reason=st.text_area("Perché? (facoltativo)")
        if st.form_submit_button("Conferma e continua" if s.idx<5 else "Visualizza report",type="primary"):
            s.logs.append({"Mese":(s.idx+1)*6,"Evento":e[0],"Patrimonio netto":net(a),"Liquidità":a["cash"],"Investimenti":inv(a),"Preoccupazione":emotion,"Aspetto":impact,"Decisione":choice,"PAC":pac_on,"Motivo":reason,"Vendita forzata":s.forced})
            if s.idx==5: s.phase="report"
            else:
                apply(s.a,choice,cfg); s.contribute=pac_on; s.idx+=1; advance()
            st.rerun()
else:
    st.header("3. Report per il consulente")
    df=pd.DataFrame(s.logs); h=pd.DataFrame(s.history)
    c,d,f=st.columns(3)
    c.metric("Patrimonio finale",eur(net(s.a)),eur(net(s.a)-net(s.initial)))
    d.metric("Senza interventi",eur(net(s.base)))
    f.metric("Preoccupazione media",f"{df.Preoccupazione.mean():.1f}/10")
    st.line_chart(h.set_index("Mese")[["Patrimonio netto","Senza interventi"]])
    st.write(f"Tolleranza dichiarata: {s.cfg['risk']}/5. Aspetto più citato: {df.Aspetto.mode().iloc[0]}. Decisioni difensive dichiarate: {df.Decisione.isin(['Riduci azioni del 50%','Liquida gli investimenti']).sum()}/6.")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.subheader("Spunti di confronto")
    st.write("Quali perdite hanno suscitato maggiore preoccupazione? Le decisioni erano motivate da esigenze di liquidità o da emozioni? La riserva è sufficiente? Come cambierebbe la strategia rispetto agli obiettivi?")
    st.caption("L’ultima decisione è ipotetica e non modifica il risultato finale. Il benchmark mantiene il PAC iniziale e non effettua interventi discrezionali; entrambi coprono automaticamente eventuali deficit. Nessun punteggio clinico o psicometrico.")
    st.download_button("Scarica registro CSV",df.to_csv(index=False,sep=";").encode("utf-8-sig"),"risklab_report.csv","text/csv")
    if st.button("Nuova simulazione"):
        st.session_state.clear(); st.rerun()
st.divider()
st.caption("Modello semestrale semplificato: valori nominali, senza tasse, costi di transazione o interessi sul nuovo debito. Gli eventi sono ipotetici e il loro ordine è casuale. Nessuna persistenza applicativa dei dati; evitare informazioni identificative.")
