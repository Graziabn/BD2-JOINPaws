# 🎮 BD2 - Steam Store Games NoSQL Project

## 📌 Descrizione
Questo progetto, sviluppato per il corso di Basi di Dati 2, ha l’obiettivo di progettare e implementare un sistema basato su database NoSQL per la gestione e analisi di dati relativi ai videogiochi.

Il sistema utilizza MongoDB e si basa sul dataset pubblico Steam Store Games, che include informazioni su giochi, sviluppatori, publisher, generi e piattaforme.

Per supportare operazioni CRUD e simulare scenari realistici, il sistema verrà esteso con dati sintetici relativi a utenti e recensioni.

---

## 🎯 Obiettivi del progetto
- Modellare un database NoSQL con più collection correlate
- Implementare operazioni CRUD su entità dinamiche (utenti e recensioni)
- Realizzare query e join tra collection 
- Gestire indici per migliorare le prestazioni
- Analizzare le performance con benchmark
- Fornire una semplice interfaccia utente per l’interazione

---

## 📊 Dataset
Dataset principale:
- Steam Store Games Dataset  
  https://www.kaggle.com/datasets/nikdavis/steam-store-games

Contiene informazioni su:

- giochi
- sviluppatori
- publisher
- generi
- piattaforme
- rating e statistiche di utilizzo

---

## ⚙️ Tecnologie previste
- MongoDB
- Python (per preprocessing e import dati)
- Backend: Python(framework applicativo da definire)
- Frontend: interfaccia web minimale

---

## Preprocessing dei dati

Il dataset viene preprocessato tramite script Python per renderlo coerente con il modello documentale di MongoDB.

Trasformazioni effettuate:
- gestione dei valori mancanti (developer, publisher)
- conversione dei campi multivalore (genres, platforms, categories, steamspy_tags) in array
- standardizzazione del campo release_date
- conversione dei campi numerici
- trasformazione del campo owners in:
- owners_min
- owners_max
### Output:
- games_cleaned.json → pronto per MongoDB
- games_cleaned.csv → per debug/controllo

---

## Generazione dati sintetici

Per supportare le funzionalità applicative, vengono generati:

- Users
- identificativo univoco
- username
- email
- generi preferiti
- Reviews
- collegamento a utente (user_id)
- collegamento a gioco (appid)
- rating (1–10)
- commento

Questi dati permettono di implementare:

- CRUD completo
- join tra collection (es. recensioni + giochi)

---

## 🧪 Validazione dei dati

È stato implementato uno script di controllo (sanity_check.py) che verifica:

- consistenza tra utenti, giochi e recensioni
- assenza di duplicati
- validità dei riferimenti (user_id, appid)
- correttezza dei tipi di dato


---


## Esecuzione

```bash
pip install -r requirements.txt
python scripts/preprocess.py
python scripts/generate_users.py
python scripts/generate_reviews.py
python scripts/sanity_check.py

```

## 📂 Struttura della repository
``` bash
BD2-SteamStoreGames/
│
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── steam.csv
│   └── processed/
│       ├── games_cleaned.json
│       ├── users_seed.json
│       └── reviews_seed.json
│
├── scripts/
│   ├── preprocess.py
│   ├── generate_users.py
│   ├── generate_reviews.py
│   └── sanity_check.py
│
├── docs/
├── src/
├── README.md
└── .gitignore
```

---



## 🧱 Modellazione MongoDB

### 📄 Descrizione

È stata completata la modellazione del database MongoDB a partire dal dataset preprocessato (`games_cleaned.json`), con separazione delle entità e introduzione di relazioni tra collection.

---

### 📦 Collection

Sono state create le seguenti collection:

- `games`
- `developers`
- `publishers`
- `genres`
- `platforms`
- `users`
- `reviews`

---

### 🔄 Trasformazione dati

È stato sviluppato uno script (`build_collections.py`) che:

- genera le collection derivate (`developers`, `publishers`, `genres`, `platforms`)
- crea `games_mongo.json` con riferimenti tramite ID

---

### 🔗 Relazioni

Le relazioni tra collection sono implementate tramite identificatori univoci.

Esempio:

```json
{
  "appid": 10,
  "developer_ids": ["developer_valve"],
  "genre_ids": ["genre_action"]
} 
```

---

## Query MongoDB e aggregation pipeline

Dopo l’import dei file JSON in MongoDB, il progetto include query di esempio e aggregation pipeline per verificare i dati importati e dimostrare le relazioni tra collection.

I file sono contenuti nella cartella `queries/`:

- `queries/basic_queries.mongodb.js`
- `queries/aggregation_pipelines.mongodb.js`

### Query base

Il file `basic_queries.mongodb.js` contiene query di lettura sulle collection principali, tra cui:

- conteggio dei documenti per collection
- visualizzazione di documenti di esempio da `games`, `users`, `reviews`, `genres` e `platforms`
- ricerca giochi per nome
- ricerca giochi per id genere
- ricerca giochi per id piattaforma
- ricerca recensioni filtrate per rating
- ricerca utenti per genere preferito

### Aggregation pipeline

Il file `aggregation_pipelines.mongodb.js` contiene aggregation pipeline usate per analizzare i dati e dimostrare i collegamenti tra collection tramite `$lookup`.

Le pipeline implementate includono:

- media dei rating per gioco
- join tra `reviews` e `games`
- join tra `reviews`, `users` e `games`
- media dei rating per gioco con dettagli del gioco
- numero di giochi per genere

Le principali relazioni verificate sono:

| Relazione | Descrizione |
|---|---|
| `reviews.appid` → `games.appid` | collega ogni recensione al gioco recensito |
| `reviews.user_id` → `users._id` | collega ogni recensione all’utente che l’ha scritta |
| `games.genre_ids` → `genres._id` | collega ogni gioco ai relativi generi |
| `games.platform_ids` → `platforms._id` | collega ogni gioco alle piattaforme supportate |

### Come eseguire le query

Aprire `mongosh` dalla root del progetto e selezionare il database: steam_store_games


---

## Operazioni CRUD

Il progetto include uno script MongoDB dedicato alla verifica delle operazioni CRUD sulle collection `users` e `reviews`.

Il file si trova in:

```text
mongodb/queries/crud_users_reviews.mongodb.js

```
---
## Requisiti del progetto

Il progetto è progettato per soddisfare i requisiti minimi:

- ≥ 5 collection
- CRUD completo
- almeno una join tra collection
- utilizzo di indici e benchmark
- interfaccia utente
- workflow Git completo (issue, branch, PR, review)
- README replicabile

## 🚧 Stato del progetto
- ✔ Setup repository completato
- ✔ Preprocessing dataset completato
- ✔ Generazione dati sintetici completata
- ✔ Modellazione MongoDB
- 🔄 In corso: CRUD, query, indici, UI
