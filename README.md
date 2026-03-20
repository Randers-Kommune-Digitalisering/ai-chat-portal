# Vue-Python-Template
Template for vue and python projects.
NB: backend endpoints er åbne udtil (samme som frontend'en). Hvis der skal bruges en "rigtig" backend - deploy [vue](https://github.com/Randers-Kommune-Digitalisering/vue-js-template) og [flask](https://github.com/Randers-Kommune-Digitalisering/python-app-template) i hver sin pod.

## Kørsel af frontend + backend i docker
* Kør ```docker-compose up``` i top dir
* Backend på port 8080, frontend på port 3000

## Kørsel af Frontenden(Vue)
* CD hen til vue folder: ``` cd vue ```
* Installerer afhængigheder: ``` npm install ```
* Compile, hot reload og start frontenden: ``` npm run dev ```

## Kørsel af Bakcenden(Python)
* Start applikationen: ``` python flask/src/main.py ```

## Udviklings commands:
* Bygge docker image: ```docker build -t vue-python-template .```
* Kør container ud fra det image man byggede: ```docker run -p 8080:8080 vue-python-template```
* Lint: ```flake8 python/src tests --count --select=E9,F63,F7,F82 --show-source --statistics```
* Unit tests: ``` pytest ```

## Security: Sikret indlæsning af samtaler (portal → iframe chat-app)

Applikationen består af en portal (Vue + Flask) der indlejrer en separat chat-app i en iframe.
For at undgå at en bruger kan spoofe et vilkårligt `conversationId` (som er et heltal og kan gættes),
bruger portalen nu en kortlivet, signeret **load-permit** (JWT/JWS) når en samtale skal indlæses.

### Hvordan det virker (portal)
- Når en bruger klikker på en samtale, kalder portalen `POST /api/conversations/<id>/load-permit`.
- Flask verificerer at den autentificerede session-bruger ejer samtalen (`Conversation.user_email == session.user.email`).
- Flask udsteder et signeret permit (TTL typisk ~60 sek), og portalen sender kun `{ permit }` til iframe via `postMessage`.

### Chat-app ændringer (skal implementeres i chat-app repo)
Chat-app må **ikke** acceptere rå `{ id, userEmail }` fra `postMessage` længere.

**1) Chat-app frontend (i iframe)**
- I `window.addEventListener('message', ...)`:
	- Validate `event.origin` mod en allowlist (portal origin(s)).
	- Accepter kun beskeder med formen `{ type: 'LOAD_CONVERSATION', version: 2, permit: '<jwt>' }`.
	- Send `permit` til chat-app backend og indlæs samtalen derfra.
	- Ignorér/afvis legacy messages der indeholder `id`/`userEmail`.

**2) Chat-app backend (Python)**
- Tilføj endpoint, fx `POST /api/conversations/load`.
- Validér permit server-side:
	- Verify signatur (RS256).
	- Verify `iss`, `aud`, og `exp`.
	- Extract `conversation_id` fra permit og load samtalen ud fra den værdi.
	- Extract `user_email` fra permit og brug det som ekstra check (DB-scope).
	- Acceptér ikke et separat conversation id fra client.

**3) Sikkerheds-headere**
- Chat-app bør sætte `Content-Security-Policy: frame-ancestors <portal-origins>` for at forhindre embedding fra andre sites.

### Konfiguration (portal)
Portalens permit-udstedelse styres af env vars:
- `CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM` (påkrævet; RS256 private key PEM)
- `CONVERSATION_LOAD_PERMIT_ISSUER` (default `gpt-dashboard-portal`)
- `CONVERSATION_LOAD_PERMIT_AUDIENCE` (default `chat-app`)
- `CONVERSATION_LOAD_PERMIT_TTL_SECONDS` (default `60`)
- `CONVERSATION_LOAD_PERMIT_KID` (default `v1`)


### Oprettelse af RSA keypair using OpenSSL
Generér private key:
```shell
openssl genrsa -out permit_private.pem 2048
```

Extract public key (for chat-app):
```shell
openssl rsa -in permit_private.pem -pubout -out permit_public.pem
```

**Bemærk**: Portalen udsteder permits med **RS256**. Chat-app skal derfor verificere permit med den tilhørende **public key**.


