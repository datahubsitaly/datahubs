# Cyber Incident Simulation Game - ADaM Security Training

Un gioco di simulazione interattivo per testare e certificare la preparazione dei dipendenti nel riconoscere e gestire incidenti di sicurezza informatica in un ambiente Microsoft 365 con chatbot ADaM (Copilot).

## Descrizione

Questo simulatore permette di testare le competenze di sicurezza informatica dei dipendenti attraverso scenari realistici di incidenti. Il gioco valuta:

- Capacità di identificare incidenti di sicurezza
- Gestione delle fasi di risposta (Riconoscimento, Analisi, Contenimento, Mitigazione)
- Conformità a standard internazionali (ISO 27001, Annex A.16, GDPR, NIS2)
- Tempi di reazione e decisioni sotto stress

## Contesto Aziendale

L'azienda simulata ha le seguenti caratteristiche:
- ~100 dipendenti che lavorano frequentemente da remoto
- Ambiente Microsoft 365 (nessun server interno)
- Chatbot ADaM creati con Microsoft Copilot per uso interno

## Tipi di Incidenti

Il gioco simula diversi tipi di incidenti:
- **Phishing** - Email fraudolente e compromissione credenziali
- **Data Leak** - Esposizione non autorizzata di dati
- **Accesso non autorizzato** - Utilizzo improprio di account o sistemi
- **Contaminazione output** - Dati riservati esposti tramite ADaM
- **Contaminazione input** - Dati sensibili inseriti nei prompt
- **Manipolazione prompt** - Prompt injection attacks
- **Integrità risposte** - Allucinazioni e informazioni errate

## Livelli di Difficoltà

### 1. Pivello
- Target: Utenti senza esperienza di sicurezza
- Formato: Domande a risposta multipla (3 opzioni, 1 corretta)
- Scenari: 3 scenari base
- Obiettivo: Comprendere la logica e le basi della sicurezza

### 2. Principiante
- Target: Utenti con conoscenze base
- Formato: Scenari con prove evidenti
- Scenari: 3 scenari semplici (singolo vettore, utente collaborativo)
- Valutazione: Azioni per ogni fase + timing

### 3. Intermedio
- Target: Utenti con esperienza moderata
- Formato: Scenari che richiedono correlazione di eventi
- Scenari: 3 scenari complessi
- Features: Include "inject events" (eventi imprevisti)
- Valutazione: Gestione multitasking e ri-prioritizzazione

### 4. Esperto
- Target: Professionisti della sicurezza
- Formato: Attacchi multi-fase nascosti (APT-style)
- Scenari: 3 scenari molto complessi
- Features: Timeline lunghe, forensics, inject multipli
- Valutazione: Analisi approfondita e conformità normativa completa

## Sistema di Valutazione

### Fasi Valutate

Per ogni scenario (tranne Pivello), vengono valutate 4 fasi:

1. **Riconoscimento** (max 25 punti)
   - Identificazione corretta del tipo di incidente
   - Classificazione della gravità
   - Attivazione del protocollo appropriato

2. **Analisi** (max 25 punti)
   - Raccolta e analisi log appropriati
   - Identificazione dello scope dell'incidente
   - Determinazione della causa root

3. **Contenimento** (max 25 punti)
   - Azioni immediate per limitare il danno
   - Isolamento dei sistemi compromessi
   - Preservazione delle evidenze

4. **Mitigazione** (max 25 punti)
   - Risoluzione completa dell'incidente
   - Implementazione di misure preventive
   - Documentazione e lessons learned

### Criteri di Scoring

Per ogni fase, il punteggio si basa su:
- **Azioni intraprese** (60% del punteggio): Completezza e correttezza delle azioni
- **Timing** (40% del punteggio): Tempestività rispetto al tempo ideale

### Conformità Normativa

Ogni scenario viene valutato per conformità a:

- **ISO 27001**: Gestione della sicurezza delle informazioni
- **Annex A.16**: Gestione degli incidenti di sicurezza
- **GDPR**: Protezione dati personali (Art. 32-34)
- **NIS2**: Direttiva sicurezza reti e sistemi (scenari critici)

### Pokemon Ranking System

Al termine, ricevi un rank basato sul punteggio medio:

| Punteggio | Pivello | Principiante | Intermedio | Esperto |
|-----------|---------|--------------|------------|---------|
| 90-100 | Pikachu | Charizard | Dragonite | Mewtwo |
| 75-89 | Eevee | Arcanine | Gyarados | Articuno |
| 60-74 | Squirtle | Wartortle | Machoke | Alakazam |
| 40-59 | Caterpie | Pidgey | Rattata | Magikarp |
| 0-39 | Uovo | Uovo | Magikarp | Magikarp |

## Installazione

### Prerequisiti

- Python 3.8 o superiore
- pip (gestore pacchetti Python)

### Setup

1. Clona il repository:
```bash
git clone <repository-url>
cd datahubs
```

2. Installa le dipendenze:
```bash
pip install -r requirements.txt
```

3. Avvia l'applicazione:
```bash
python app.py
```

4. Apri il browser all'indirizzo:
```
http://localhost:5000
```

## Utilizzo

### 1. Avvio del Gioco

- Inserisci il tuo nome
- Seleziona il livello di esperienza appropriato
- Clicca "Inizia Simulazione"

### 2. Durante il Gioco

**Per livello Pivello:**
- Leggi lo scenario
- Seleziona la risposta che ritieni corretta
- Clicca "Conferma Risposta"
- Ricevi feedback immediato

**Per altri livelli:**
- Leggi attentamente la descrizione dell'incidente
- Analizza gli indizi forniti
- Per ogni fase, descrivi:
  - Le azioni specifiche che intraprenderesti
  - Il tempo stimato necessario (in minuti)
- Attenzione agli "inject events" (eventi imprevisti)
- Clicca "Invia Risposta"

### 3. Inject Events (Intermedio/Esperto)

Durante lo scenario, potrebbe apparire un **evento imprevisto** in un box rosso:
- Leggi attentamente l'evento
- Descrivi come gestiresti la situazione
- Valuta se cambiare le priorità
- Clicca "Gestisci Evento"

### 4. Feedback e Report

Dopo ogni scenario ricevi:
- Punteggio totale e per fase
- Valutazione della conformità normativa
- Feedback su punti di forza e aree di miglioramento
- Azioni mancanti o critiche

Al termine dei 3 scenari:
- **Pokemon Rank** personalizzato
- Statistiche complete (punteggio medio, tempo totale)
- Conformità normativa aggregata
- Dettaglio di ogni scenario
- Feedback globale e raccomandazioni

## Struttura del Progetto

```
datahubs/
├── app.py                      # Backend Flask principale
├── requirements.txt            # Dipendenze Python
├── README.md                  # Questa documentazione
├── app/
│   ├── scenarios/
│   │   └── incidents.json     # Database scenari incidenti
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css      # Stili applicazione
│   │   └── js/
│   │       └── app.js         # Logica frontend
│   └── templates/
│       └── index.html         # Template HTML principale
└── instance/
    └── game.db                # Database SQLite (generato automaticamente)
```

## API Endpoints

L'applicazione espone i seguenti endpoint REST:

- `POST /api/start` - Inizia una nuova sessione di gioco
- `GET /api/scenario/current` - Ottiene lo scenario corrente
- `POST /api/scenario/submit` - Invia la risposta allo scenario
- `GET /api/inject` - Ottiene l'inject event (se applicabile)
- `POST /api/inject/submit` - Invia risposta all'inject
- `GET /api/report/<session_id>` - Ottiene il report finale

## Database

L'applicazione usa SQLite con due tabelle principali:

### GameSession
- Memorizza informazioni sulla sessione di gioco
- Nome giocatore, livello esperienza, punteggio finale, Pokemon rank

### ScenarioResult
- Memorizza i risultati di ogni scenario
- Punteggi per fase, tempi, conformità, azioni intraprese

## Personalizzazione

### Aggiungere Nuovi Scenari

Modifica `app/scenarios/incidents.json` aggiungendo scenari nella sezione appropriata:

```json
{
  "id": "esp_004",
  "tipo": "Tipo Incidente",
  "descrizione": "Descrizione dettagliata...",
  "indizi": ["Indizio 1", "Indizio 2"],
  "azioni_corrette": ["Azione 1", "Azione 2"],
  "fasi": {
    "riconoscimento": {
      "tempo_ideale": 10,
      "azioni": ["Azione attesa 1", "Azione attesa 2"],
      "score_max": 25
    },
    ...
  },
  "conformita": {
    "iso27001": true,
    "annex_a16": true,
    "gdpr": true
  },
  "inject": {
    "timing": "durante_analisi",
    "descrizione": "Descrizione inject...",
    "risposta_corretta": "Risposta ideale...",
    "score": 15
  }
}
```

### Modificare i Criteri di Valutazione

Modifica le funzioni in `app.py`:
- `score_actions()` - Valutazione delle azioni
- `score_timing()` - Valutazione dei tempi
- `check_*_compliance()` - Conformità normativa
- `get_pokemon_rank()` - Sistema di ranking

## Best Practices per gli Utenti

### Suggerimenti per Massimizzare il Punteggio

1. **Sii specifico**: Descrivi azioni concrete (es. "Reset password account compromesso" invece di "Sistemare l'account")

2. **Pensa alla conformità**: Menziona esplicitamente GDPR, ISO 27001 quando rilevante

3. **Documenta**: Includi sempre azioni di documentazione e comunicazione

4. **Prioritizza**: Per gli inject, valuta se l'evento imprevisto è davvero più critico dell'incidente in corso

5. **Usa i tool giusti**:
   - Azure AD per gestione identità
   - Message Trace per email
   - UAL (Unified Audit Log) per SharePoint
   - Security & Compliance Center per DLP

## Riferimenti Normativi

### ISO 27001 - Annex A.16
- A.16.1.1: Responsabilità e procedure
- A.16.1.2: Reporting degli incidenti
- A.16.1.4: Valutazione e decisioni sugli eventi
- A.16.1.5: Risposta agli incidenti
- A.16.1.7: Raccolta di evidenze

### GDPR
- Art. 32: Sicurezza del trattamento
- Art. 33: Notifica violazione al Garante (72 ore)
- Art. 34: Comunicazione violazione agli interessati

### NIS2
- Gestione incidenti per infrastrutture critiche
- Notifica alle autorità nazionali competenti
- Cooperazione con CSIRT

## Troubleshooting

### L'applicazione non si avvia

```bash
# Verifica che tutte le dipendenze siano installate
pip install -r requirements.txt

# Verifica la versione di Python
python --version  # Deve essere 3.8+
```

### Errore "Port already in use"

```bash
# Cambia porta in app.py (ultima riga)
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Database corrotto

```bash
# Elimina il database e riavvia (tutti i dati saranno persi)
rm instance/game.db
python app.py
```

## Contributi

Per contribuire al progetto:
1. Fork del repository
2. Crea un branch per la feature (`git checkout -b feature/nuova-feature`)
3. Commit delle modifiche (`git commit -m 'Aggiunge nuova feature'`)
4. Push al branch (`git push origin feature/nuova-feature`)
5. Apri una Pull Request

## Licenza

Questo progetto è distribuito sotto licenza MIT.

## Contatti

Per domande o supporto, apri una issue nel repository.

---

**Disclaimer**: Questo è uno strumento di formazione. Le simulazioni sono basate su scenari realistici ma non sostituiscono formazione professionale certificata in cybersecurity.
