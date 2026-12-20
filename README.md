# RiskLab 3.0 • Simulatore di vita finanziaria

Prototipo educativo in italiano per il colloquio tra cliente e consulente. Usa esclusivamente dati inventati. Le risposte descrivono ciò che accade nella sessione. Non sono un test psicometrico o MiFID validato, una previsione o una raccomandazione.

## Prima prova sul Mac
Estrai lo ZIP in una cartella dedicata. Serve Python 3.11 o 3.12 e Internet per scaricare le dipendenze. Apri Terminale, scrivi `cd ` seguito da uno spazio, trascina la cartella estratta nella finestra e premi Invio. Esegui `bash Avvia_Mac.command`. Lo script crea un ambiente Python locale .venv e avvia Streamlit. Se il browser non si apre, usa l'indirizzo locale stampato dal terminale. Ferma il server con Ctrl+C. Non caricare .venv su GitHub.

## Avvio manuale
Da un ambiente Python dedicato nella cartella estratta esegui
```
python -m pip install -r requirements.txt
python -m unittest -v
python -m streamlit run app.py
```
Su Windows puoi usare py al posto di python. Testato su Linux con Python 3.12, Streamlit 1.68, Plotly 6.9 e ReportLab 4.4.

## Aggiornamento di GitHub
1. Conserva una copia della vecchia versione. Nella radice del repository risklab scegli Add file → Upload files.
2. Carica insieme tutti i file .py, requirements.txt e README.md. Sostituisci i file omonimi della 2.0. Evita ZIP, dati, report e cartelle locali.
3. Conferma con Commit changes. Per una nuova app su Streamlit Community Cloud scegli repository, ramo e app.py nella radice. Se esiste già un deploy controlla che punti allo stesso ramo e percorso.
4. Prova il percorso demo fino al download PDF prima di inviare l'indirizzo. Il pacchetto da solo non pubblica il sito.

## Traccia per una demo breve
Scegli Prova la famiglia demo. Con +12 mesi arrivi al primo anno. Premi Avvia e lascia attiva la pausa sulle notizie. Nel percorso A osserva i mesi 17, 19, 21 e 23. Chiedi che cosa pesa di più tra casa, lavoro e conto. Registra una scelta, eventualmente con preoccupazione e motivo. Prova a sospendere il PAC impostandolo a zero, poi vendi una parte delle azioni. Avanza fino al mese 60 e seleziona la decisione da escludere. Scarica i file prima del reset.
La modalità automatica usa intervalli indicativi. +12 mesi salta le notizie intermedie, sempre consultabili nei dettagli. La richiesta di confronto è solo simulata. I secondi registrati decorrono dall'ingresso nel mese, incluse pause e distrazioni. Il silenzio non è interpretato come una preferenza.

## Modello
- Ogni mese applica rendimenti, commissione annua equivalente, variazioni immobiliari e svalutazione auto del 12% annuo. Segue il bilancio con spese indicizzate, redditi nominali, rata costante, eventi e PAC. Le operazioni manuali avvengono a fine mese. Nessuna imposta, costo di negoziazione o interesse sul conto.
- I tre percorsi sono ripetibili e sintetici. I tagli al reddito per settore sono ipotesi narrative. Per importare mercati propri carica un CSV UTF-8 con almeno 60, 120 o 240 righe mensili in ordine cronologico, senza date, con questa intestazione esatta e numeri percentuali. Esempio di formato
```
azioni;obbligazioni;oro;casa;terreni;inflazione
-2,5;0,2;1;0;0;0,15
```
  Lo scenario del CSV mantiene gli eventi familiari ipotetici. Nessuna serie storica reale inclusa.
- Il conto comprende la riserva, utilizzabile per emergenze. Investimenti volontari e PAC usano solo l'eccedenza. In caso di deficit gli investimenti sono venduti proporzionalmente. Eventuali scoperti vengono riportati senza interessi e compensati con le successive entrate.
- Obiettivi nominali in ordine di priorità, senza acquisto automatico. Gli importi restano assegnati anche dopo la scadenza. Il confronto alla scadenza precede le decisioni manuali di quel mese.
- Il calo dal picco usa un indice di rendimento degli investimenti al netto dei costi, fermo nei mesi senza titoli. Il piano di confronto conserva impostazioni iniziali e vendite automatiche. La ripetizione senza una decisione replica gli altri ordini per importo fino al massimo disponibile.
- Nessun database applicativo. Streamlit elabora i dati sul server e i download restano sul dispositivo. Evita informazioni personali anche nelle note e nell'intestazione. Prima di un utilizzo con clienti reali occorre valutare privacy, sicurezza e perimetro del servizio.
