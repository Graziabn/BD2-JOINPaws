# 🎮 BD2 - Steam Store Games NoSQL Project

## Descrizione
Questo progetto, sviluppato per il corso di Basi di Dati 2, ha l’obiettivo di progettare e implementare un sistema basato su database NoSQL per la gestione e analisi di dati relativi ai videogiochi.

Il sistema utilizza MongoDB e si basa sul dataset pubblico Steam Store Games, che include informazioni su giochi, sviluppatori, publisher, generi e piattaforme.

Per supportare operazioni CRUD e simulare scenari realistici, il sistema è esteso con dati sintetici relativi a utenti e recensioni.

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

## Tecnologie utilizzate

- MongoDB
- Python
- Flask
- PyMongo
- MongoDB Compass / mongosh

---

## 🧪Preprocessing dei dati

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

## 📝Generazione dati sintetici

Per supportare le funzionalità applicative, sono stati generati:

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

## 🧱 Modellazione MongoDB

### Descrizione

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

### Trasformazione dati

È stato sviluppato uno script (`build_collections.py`) che:

- genera le collection derivate (`developers`, `publishers`, `genres`, `platforms`)
- crea `games_mongo.json` con riferimenti tramite ID

---


## ✔️ Validazione dei dati

È stato implementato uno script di controllo (sanity_check.py) che verifica:

- consistenza tra utenti, giochi e recensioni
- assenza di duplicati
- validità dei riferimenti (user_id, appid)
- correttezza dei tipi di dato


---



## Execution flow

Questa sezione descrive il flusso corretto per eseguire e verificare il progetto a partire da una copia locale del repository.

Il progetto assume che MongoDB sia installato e avviato in locale sulla porta predefinita:
```text
mongodb://localhost:27017
``` 
Il database utilizzato è:  
```text
steam_store_games
``` 


### 1. Setup Ambiente

Dalla root del progetto, eseguire i seguenti comandi per creare e attivare l'ambiente virtuale e installare le dipendenze:

​```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
​```



### 2. Validazione e Import Dati

#### Sanity Check

Prima dell'import, verificare la validità dei file JSON processati:

​```bash
python scripts/sanity_check.py
​```

#### Import in MongoDB

Importare le collection nel database:

​```bash
python scripts/import_to_mongo.py
​```

Lo script popola le seguenti collection principali:

| Collection   | Descrizione     |
|--------------|-----------------|
| `games`      | Dati sui giochi |
| `developers` | Sviluppatori    |
| `publishers` | Publisher       |
| `genres`     | Generi          |
| `platforms`  | Piattaforme     |
| `users`      | Utenti          |
| `reviews`    | Recensioni      |



### 3. Script MongoDB

Dopo l'import, eseguire gli script tramite **MongoDB Compass** oppure **mongosh**, selezionando il database `steam_store_games`.

### Ordine di Esecuzione

```
1. src/queries/crud_users_reviews.mongodb.js
2. src/queries/basic_queries.mongodb.js
3. src/queries/aggregation_pipelines.mongodb.js
4. src/queries/benchmarks/benchmark_indexes.mongodb.js   ← prima degli indici
5. src/queries/indexes/create_indexes.mongodb.js
6. src/queries/benchmarks/benchmark_indexes.mongodb.js   ← dopo gli indici
```

#### Cosa Verificano gli Script

- **CRUD** su `users` e `reviews`
- **Query base** sulle collection
- **Aggregation pipeline** e operatori `$lookup`
- **Benchmark** delle performance prima e dopo la creazione degli indici

---

### 4. Backend Flask

Avviare il server backend:

​```bash
python src/backend/app.py
​```

Verificare che il server sia attivo:

​```bash
curl http://127.0.0.1:5000/health
​```

---

### 5. Test API Reviews

Con il backend attivo, testare gli endpoint principali:

​```bash
curl http://127.0.0.1:5000/reviews
curl http://127.0.0.1:5000/games/817440/reviews
​```

### Endpoint Disponibili

| Metodo   | Route                    | Descrizione            |
|----------|--------------------------|------------------------|
| `GET`    | `/reviews`               | Lista recensioni       |
| `GET`    | `/games/<appid>/reviews` | Recensioni di un gioco |
| `POST`   | `/reviews`               | Crea recensione        |
| `PUT`    | `/reviews/<review_id>`   | Modifica recensione    |
| `DELETE` | `/reviews/<review_id>`   | Elimina recensione     |

### 6. Test UI


```powershell
http://127.0.0.1:5000/ui
```

---

## Interfaccia utente Flask

Il progetto include una semplice interfaccia web sviluppata con Flask, pensata per simulare un flusso utente minimale in stile Steam Store.

La UI permette di:

* visualizzare una pagina welcome;
* esplorare il catalogo dei giochi;
* cercare giochi per nome;
* filtrare i giochi per genere, piattaforma e rating minimo;
* visualizzare il dettaglio di un gioco;
* leggere le recensioni associate a un gioco;
* inserire una nuova recensione;
* visualizzare una dashboard del profilo utente simulato;
* consultare le recensioni scritte dall’utente corrente;
* modificare una recensione esistente;
* eliminare una recensione esistente.

Per semplicità, non è stato implementato un sistema di autenticazione.
La UI utilizza un utente corrente simulato, recuperato dalla collection `users`.

### Route UI disponibili

| Route                              | Descrizione                                 |
| ---------------------------------- | ------------------------------------------- |
| `/ui`                              | Pagina welcome dell’applicazione            |
| `/ui/games`                        | Catalogo giochi con ricerca e filtri        |
| `/ui/games/<appid>`                | Pagina dettaglio di un gioco                |
| `/ui/games/<appid>/reviews`        | Alias della pagina dettaglio con recensioni |
| `/ui/games/<appid>/reviews/create` | Creazione recensione tramite form           |
| `/ui/profile`                      | Dashboard del profilo utente simulato       |
| `/ui/reviews/<review_id>/edit`     | Modifica recensione tramite form            |
| `/ui/reviews/<review_id>/delete`   | Eliminazione recensione tramite form        |

### Dashboard utente

La dashboard utente mostra:

* informazioni dell’utente simulato;
* username, email e display name;
* generi preferiti;
* numero totale di recensioni scritte;
* rating medio assegnato dall’utente;
* elenco delle recensioni scritte dall’utente;
* gioco associato a ogni recensione;
* link alla pagina dettaglio del gioco recensito.

La dashboard usa una aggregation pipeline con `$lookup` per collegare le recensioni ai giochi:

```text
users → reviews → games
```

In questo modo la UI dimostra non solo operazioni CRUD, ma anche l’utilizzo applicativo delle relazioni tra collection MongoDB.


## 📂 Struttura della repository

```bash
BD2-SteamStoreGames/
│
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── steam.csv
│   └── processed/
│       ├── games_cleaned.json
│       ├── games_mongo.json
│       ├── users_seed.json
│       ├── reviews_seed.json
│       ├── developers.json
│       ├── publishers.json
│       ├── genres.json
│       └── platforms.json
│
├── scripts/
│   ├── preprocess.py
│   ├── build_collections.py
│   ├── generate_users.py
│   ├── generate_reviews.py
│   └── sanity_check.py
│
├── src/
│   ├── backend/
│   ├───├──  static/
│   │   ├── style.css
│   │   └── hero-pattern.svg
│   ├───├─ templates/
│   │   ├── index.html
│   │   ├── games.html
│   │   ├── game_detail.html
│   │   └── profile.html
│   ├── __init__.py
│   ├── app.py
│   └── db.py
│   │   
│   └── queries/
│       ├── basic_queries.mongodb.js
│       ├── aggregation_pipelines.mongodb.js
│       ├── crud_users_reviews.mongodb.js
│       ├── indexes/
│       │   └── create_indexes.mongodb.js
│       └── benchmarks/
│           └── benchmark_indexes.mongodb.js
├── docs/
├── README.md
└── .gitignore

```
---




### Relazioni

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


## API CRUD recensioni

Il backend Flask espone API HTTP per gestire le operazioni CRUD sulla collection `reviews`.

| Metodo | Route | Descrizione |
|---|---|---|
| `GET` | `/reviews` | Restituisce un elenco di recensioni |
| `GET` | `/games/<appid>/reviews` | Restituisce le recensioni associate a un gioco |
| `POST` | `/reviews` | Inserisce una nuova recensione |
| `PUT` | `/reviews/<review_id>` | Modifica una recensione esistente |
| `DELETE` | `/reviews/<review_id>` | Elimina una recensione |

### Test API

Creazione di una recensione:

```powershell
curl -Method POST http://127.0.0.1:5000/reviews `
  -UseBasicParsing `
  -ContentType "application/json" `
  -Body '{"_id":"test-api-review-001","user_id":"test-user-001","appid":817440,"rating":8,"comment":"Test review from API","created_at":"2026-05-17","updated_at":null}'
```

Modifica di una recensione:

```powershell
curl -Method PUT http://127.0.0.1:5000/reviews/test-api-review-001 `
  -UseBasicParsing `
  -ContentType "application/json" `
  -Body '{"rating":9,"comment":"Updated test review from API","updated_at":"2026-05-26"}'
```
Eliminazione di una recensione:

```powershell
curl -Method DELETE http://127.0.0.1:5000/reviews/test-api-review-001 `
  -UseBasicParsing
```
Risultato atteso:

```json
{
  "deleted_count": 1,
  "message": "Review deleted successfully"
}
```

## API CRUD users

Il backend Flask espone API HTTP per gestire le operazioni CRUD sulla collection `users`.

| Metodo | Route | Descrizione |
|---|---|---|
| `GET` | `/users` | Restituisce un elenco di utenti |
| `GET` | `/users/<user_id>` | Restituisce un singolo utente |
| `POST` | `/users` | Inserisce un nuovo utente |
| `PUT` | `/users/<user_id>` | Modifica un utente esistente |
| `DELETE` | `/users/<user_id>` | Elimina un utente |

### Test API users

Esempio, creazione di un utente:

```powershell
curl -Method POST http://127.0.0.1:5000/users `
  -UseBasicParsing `
  -ContentType "application/json" `
  -Body '{"_id":"test-api-user-001","username":"test.api.user","email":"test.api.user@example.com","display_name":"Test API User","favorite_genres":["Action","RPG"],"created_at":"2026-05-17"}'
```
Modifica di un utente:
```powershell
curl -Method PUT http://127.0.0.1:5000/users/test-api-user-001 `
  -UseBasicParsing `
  -ContentType "application/json" `
  -Body '{"display_name":"Updated API User","favorite_genres":["Indie","Strategy"]}'
```
Eliminazione di un utente:
```powershell
curl -Method DELETE http://127.0.0.1:5000/users/test-api-user-001 `
  -UseBasicParsing
```

## 🔌 Backend Flask e connessione a MongoDB

Il progetto include un backend minimale sviluppato con **Flask** e **PyMongo** per verificare l’integrazione applicativa con MongoDB.

Il backend permette di controllare che l’applicazione riesca a comunicare correttamente con il database `steam_store_games` e a leggere dati dalle collection principali.

Il codice del backend si trova in:

`src/backend/`

### Struttura backend

```text
src/backend/
├── __init__.py
├── app.py
└── db.py
---


```
## 🔗Query MongoDB e aggregation pipeline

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

Gli script MongoDB possono essere eseguiti tramite MongoDB Compass oppure tramite `mongosh`.

Prima di eseguire gli script, selezionare il database:

```javascript
use steam_store_games
```

```text
src/queries/crud_users_reviews.mongodb.js
src/queries/basic_queries.mongodb.js
src/queries/aggregation_pipelines.mongodb.js
src/queries/benchmarks/benchmark_indexes.mongodb.js
src/queries/indexes/create_indexes.mongodb.js
src/queries/benchmarks/benchmark_indexes.mongodb.js
```

---

## 📍Operazioni CRUD

Il progetto include uno script MongoDB dedicato alla verifica delle operazioni CRUD sulle collection `users` e `reviews`.

Il file si trova in:

`src/queries/crud_users_reviews.mongodb.js`

Lo script esegue operazioni di:

- **Create**: inserimento di un utente e di una recensione di test;
- **Read**: lettura dei documenti appena inseriti;
- **Update**: modifica dei dati dell’utente e della recensione;
- **Delete**: eliminazione dei documenti di test.

Le recensioni sono collegate:

- agli utenti tramite il campo `user_id`;
- ai giochi tramite il campo `appid`.

Lo script utilizza dati di test prefissati per rendere la verifica ripetibile. Al termine dell’esecuzione, i documenti creati vengono eliminati, così il database non viene modificato permanentemente.

### Output atteso

Durante l’esecuzione dello script bisogna verificare che:

```text
insertOne  → acknowledged: true
findOne    → restituisce il documento inserito
updateOne  → matchedCount: 1, modifiedCount: 1
deleteOne  → deletedCount: 1

```

---

## 📈Indici e benchmark

### Script degli indici

Lo script per la creazione degli indici si trova in: 

`src/queries/indexes/create_indexes.mongodb.js`

Gli indici creati sono:

### Collection games

*   `name_1`: per la ricerca dei giochi tramite nome;
    
*   `genre_ids_1`: per la ricerca dei giochi tramite genere;
    
*   `appid_1`: per il collegamento tra giochi e recensioni.
    

### Collection reviews

*   `appid_1`: per il collegamento tra recensioni e giochi;
    
*   `rating_1`: per filtrare le recensioni in base al voto;
    
*   `user_id_1`: per recuperare le recensioni associate a un utente.
    

### Script dei benchmark

Le query di benchmark si trovano in:

`src/queries/benchmarks/benchmark\_indexes.mongodb.js`

I benchmark sono stati eseguiti tramite `explain("executionStats")`, che permette di confrontare il comportamento delle query prima e dopo la creazione degli indici.

I principali valori osservati sono:

*   `stage`: indica se MongoDB esegue una scansione completa della collection (COLLSCAN) oppure usa un indice (IXSCAN);
    
*   `totalDocsExamined`: numero di documenti esaminati;
    
*   `totalKeysExamined`: numero di chiavi di indice esaminate;
    
*   `executionTimeMillis`: tempo di esecuzione della query.
    

### Procedura di benchmark

Per confrontare le query con e senza indice sono stati eseguiti i seguenti passaggi:

1.  rimozione temporanea degli indici creati manualmente;
    
2.  esecuzione delle query di benchmark senza indici;
    
3.  creazione degli indici tramite lo script `create_indexes.mongodb.js`;
    
4.  riesecuzione delle stesse query di benchmark;
    
5.  confronto dei risultati ottenuti.
    

Gli indici automatici su `_id` non sono stati rimossi.

### Risultati


| Query | Indice | Stage senza indice | Stage con indice | Docs examined senza indice | Docs examined con indice | Keys examined senza indice | Keys examined con indice | Time senza indice | Time con indice |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Ricerca gioco per nome | `name_1` | `COLLSCAN` | `IXSCAN` | 27075 | 1 | 0 | 1 | 24 ms | 9 ms |
| Ricerca giochi per genere | `genre_ids_1` | `COLLSCAN` | `IXSCAN` | 27075 | 11903 | 0 | 11903 | 14 ms | 21 ms |
| Ricerca recensioni per appid | `appid_1` | `COLLSCAN` | `IXSCAN` | 1500 | 1 | 0 | 1 | 0 ms | 6 ms |
| Ricerca recensioni per rating | `rating_1` | `COLLSCAN` | `IXSCAN` | 1500 | 150 | 0 | 150 | 0 ms | 8 ms |
| Ricerca recensioni per utente | `user_id_1` | `COLLSCAN` | `IXSCAN` | 1500 | 7 | 0 | 7 | 0 ms | 8 ms |


---

### Note indici 

Nel caso della ricerca per genere, l’indice `genre_ids_1` viene utilizzato correttamente, come mostrato dal passaggio da `COLLSCAN` a `IXSCAN`. Tuttavia, il tempo di esecuzione non migliora nel benchmark locale, probabilmente perché il genere cercato ha bassa selettività e restituisce molti documenti.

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

## Stato del progetto

- ✔ Setup repository completato
- ✔ Preprocessing dataset completato
- ✔ Generazione dati sintetici completata
- ✔ Modellazione MongoDB completata
- ✔ Import dati in MongoDB verificato
- ✔ CRUD su users e reviews tramite script MongoDB completate
- ✔ Query base completate
- ✔ Aggregation pipeline e join completate
- ✔ Indici e benchmark completati
- ✔ API CRUD reviews completate e testate
- 🔄 In programma: API users
- 🔄 In programma: UI minimale
- 🔄 In programma: documentazione finale
