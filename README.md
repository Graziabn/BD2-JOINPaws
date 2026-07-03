# 🎮 BD2 — Steam Store Games NoSQL Project

## Descrizione

Progetto sviluppato per il corso di **Basi di Dati 2** con l’obiettivo di progettare e implementare un sistema NoSQL per la gestione e l’analisi di dati relativi ai videogiochi.

Il sistema utilizza **MongoDB** e si basa sul dataset pubblico **Steam Store Games**.  
Il dataset originale è stato preprocessato e arricchito con dati sintetici relativi a utenti e recensioni.

Il progetto include:

- modellazione documentale MongoDB;
- collection correlate tramite riferimenti;
- operazioni CRUD su utenti e recensioni;
- query e aggregation pipeline con `$lookup`;
- indici e benchmark;
- backend Flask;
- interfaccia web per catalogo, recensioni, profilo utente e wishlist.

Dataset di riferimento:

- Steam Store Games Dataset  
  https://www.kaggle.com/datasets/nikdavis/steam-store-games

---

## Tecnologie

- MongoDB
- Python
- Flask
- PyMongo
- Jinja
- HTML/CSS
- MongoDB Compass / mongosh

---

## Funzionalità principali

- esplorazione del catalogo Steam;
- ricerca e filtri per nome, genere, piattaforma e rating;
- visualizzazione del dettaglio di un gioco;
- gestione CRUD di utenti e recensioni;
- dashboard dell’utente simulato;
- calcolo di statistiche sulle recensioni;
- wishlist persistente con aggiunta e rimozione dei giochi;
- join tra collection tramite aggregation pipeline;
- indici e benchmark con `explain("executionStats")`.

> Per semplicità non è stato implementato un sistema di autenticazione reale.  
> La UI utilizza un utente corrente simulato recuperato dalla collection `users`.

---

## Struttura essenziale della repository

```text
BD2-SteamStoreGames/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── scripts/
│   ├── preprocess.py
│   ├── build_reference_collections.py
│   ├── generate_users.py
│   ├── generate_reviews.py
│   ├── import_to_mongo.py
│   └── sanity_check.py
├── src/
│   ├── backend/
│   │   ├── static/
│   │   ├── templates/
│   │   ├── app.py
│   │   └── db.py
│   └── queries/
│       ├── basic_queries.mongodb.js
│       ├── aggregation_pipelines.mongodb.js
│       ├── crud_users_reviews.mongodb.js
│       ├── indexes/
│       └── benchmarks/
├── requirements.txt
└── README.md
```

---

# Replicabilità

## 1. Clonare la repository

```bash
git clone <URL_REPOSITORY>
cd BD2-SteamStoreGames
```

---

## 2. Creare l’ambiente virtuale

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 3. Avviare MongoDB

Il progetto utilizza MongoDB in locale:

```text
mongodb://localhost:27017/
```

Database:

```text
steam_store_games
```

Assicurarsi che il servizio MongoDB sia attivo prima di proseguire.

---

## 4. Preparare i dati

Se i file nella cartella `data/processed/` sono già presenti, questo passaggio può essere saltato.

Eseguire gli script nell’ordine:

```bash
python scripts/preprocess.py
python scripts/build_reference_collections.py
python scripts/generate_users.py
python scripts/generate_reviews.py
```

Gli output principali vengono salvati in:

```text
data/processed/
```

Tra questi:

```text
games_cleaned.json
games_mongo.json
developers.json
publishers.json
genres.json
platforms.json
users_seed.json
reviews_seed.json
```

La wishlist non utilizza un file seed: viene popolata dinamicamente tramite la UI.

---

## 5. Importare i dati in MongoDB

```bash
python scripts/import_to_mongo.py
```

Lo script importa le collection principali e inizializza anche:

```text
wishlists
```

La collection `wishlists` viene creata vuota e riceve un indice composto univoco su:

```text
user_id + appid
```

Questo impedisce allo stesso utente di aggiungere due volte lo stesso gioco.

---

## 6. Eseguire il sanity check

Dopo l’import:

```bash
python scripts/sanity_check.py
```

Lo script verifica:

- validità dei file JSON;
- assenza di identificativi duplicati;
- coerenza tra utenti, recensioni e giochi;
- validità dei riferimenti nella wishlist;
- presenza e correttezza dell’indice univoco della wishlist.

Per controllare soltanto i file JSON senza collegarsi a MongoDB:

```bash
python scripts/sanity_check.py --skip-wishlist-check
```

---

## 7. Eseguire query, CRUD, indici e benchmark

Gli script MongoDB si trovano in:

```text
src/queries/
```

Ordine consigliato:

```text
1. src/queries/crud_users_reviews.mongodb.js
2. src/queries/basic_queries.mongodb.js
3. src/queries/aggregation_pipelines.mongodb.js
4. src/queries/benchmarks/benchmark_indexes.mongodb.js
5. src/queries/indexes/create_indexes.mongodb.js
6. src/queries/benchmarks/benchmark_indexes.mongodb.js
```

Il benchmark viene eseguito una prima volta senza gli indici manuali e una seconda volta dopo la loro creazione.

Gli script possono essere eseguiti tramite:

- MongoDB Compass;
- mongosh.

Prima dell’esecuzione selezionare il database:

```javascript
use steam_store_games
```

---

## 8. Avviare il backend Flask

```bash
python src/backend/app.py
```

Verifica rapida:

```text
http://127.0.0.1:5000/health
```

Risultato atteso:

```json
{
  "status": "ok"
}
```

---

## 9. Aprire l’interfaccia web

```text
http://127.0.0.1:5000/ui
```

Route principali:

| Route | Descrizione |
|---|---|
| `/ui` | Home |
| `/ui/games` | Catalogo con ricerca e filtri |
| `/ui/games/<appid>` | Dettaglio gioco e recensioni |
| `/ui/profile` | Dashboard dell’utente simulato |

Operazioni principali tramite form:

| Metodo | Route | Descrizione |
|---|---|---|
| `POST` | `/ui/games/<appid>/reviews/create` | Crea una recensione |
| `POST` | `/ui/reviews/<review_id>/edit` | Modifica una recensione |
| `POST` | `/ui/reviews/<review_id>/delete` | Elimina una recensione |
| `POST` | `/ui/games/<appid>/wishlist` | Aggiunge un gioco alla wishlist |
| `POST` | `/ui/games/<appid>/wishlist/delete` | Rimuove un gioco dalla wishlist |

---

## 10. Test API principali

Con Flask attivo:

```bash
curl http://127.0.0.1:5000/reviews
curl http://127.0.0.1:5000/users
curl http://127.0.0.1:5000/games/817440/reviews
```

Le API CRUD complete per `users` e `reviews` sono documentate nella documentazione tecnica del progetto.

---

## Documentazione

La documentazione completa del progetto è disponibile nella cartella:

```text
docs/
```

La documentazione descrive in dettaglio:

- analisi del dominio;
- requisiti;
- preprocessing;
- modello MongoDB;
- relazioni tra collection;
- query e aggregation pipeline;
- operazioni CRUD;
- indici e benchmark;
- backend e interfaccia web;
- wishlist;
- test e risultati.

---

## Stato del progetto

- ✅ preprocessing completato;
- ✅ generazione dati sintetici completata;
- ✅ modellazione MongoDB completata;
- ✅ query e aggregation pipeline completate;
- ✅ CRUD su utenti e recensioni completate;
- ✅ indici e benchmark completati;
- ✅ backend Flask completato;
- ✅ interfaccia web completata;
- ✅ dashboard utente completata;
- ✅ wishlist completata;
- 🔄 documentazione finale in corso.
