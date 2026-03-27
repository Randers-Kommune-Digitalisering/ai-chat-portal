# ai-chat-portal (gpt-dashboard)
Applikationen udstiller et brugerstyret, webbasseret interface til håndtering af samtaler med diverse AI-assistenter. 

AI-assistenter udstilles med sekundær applikation [ai-chat-app](https://github.com/Randers-Kommune-Digitalisering/ai-chat-app), og indlejres herefter i denne applikation. Løsningen er derfor afhængig af mindst én idriftsat AI-assistent.


## Features

Kommer ..


## Miljøvariabler

Kommer ..


## Sikret indlæsning af samtaler (portal → indlejret chat-app)

For at undgå at en bruger kan indlæse en vilkårlig samtale,
bruger portalen en signeret **load-permit** (JWT/JWS) med kort levetid, når en samtale skal indlæses.

### Portal auth flow

Når en bruger vælger en samtale i portalen, skal portalen først udstede et kortlivet, signeret **load-permit** (JWT, RS256). Permit’en sendes til iframe’en, som derefter kan bede chat-app backend om at loade samtalen.

1) **Frontend (portal) – indlæsning og messaging til iframe**

	Portalen indlejrer chat-app’en i en iframe og etablerer en parent↔iframe kommunikationskanal via `window.postMessage`.

	Når iframe’en melder klar med beskeden `{ type: 'IFRAME_READY' }`, svarer portalen med en init-besked `{ type: 'PARENT_INIT', version: 1, userEmail }`. Portalen accepterer kun beskeder fra den forventede iframe-origin (afledt fra iframe URL’en) og kun hvis `event.source` matcher den aktuelle iframe window.

	Når brugeren vil indlæse en samtale, henter portalen først et permit fra backend (se næste trin) og sender derefter kun selve permit’en til iframe’en: `{ type: 'LOAD_CONVERSATION', version: 2, permit: '<jwt>' }`.

2) **Backend (Flask) – ejerskabscheck og permit-udstedelse**

	Portalen kalder `POST /api/conversations/<id>/load-permit`.

	Backend læser den autentificerede bruger fra sessionen (`session['user'].email`). Hvis der ikke er en bruger i sessionen, returneres `401 Not authenticated`.

	Derefter slås samtalen op i databasen scoped til brugeren (samtalen skal tilhøre den aktuelle `user_email`). Hvis samtalen ikke findes for brugeren, returneres `404 Conversation not found` (for ikke at lække andre brugeres ids).

	Hvis ejerskab er ok, udsteder backend et RS256-signeret JWT med typisk lav TTL (styret af `CONVERSATION_LOAD_PERMIT_TTL_SECONDS`). Payload indeholder bl.a.:
	- `iss` / `aud` (konfigurerbart via env vars)
	- `iat` / `exp`
	- `sub` og `user_email` (brugerens email)
	- `conversation_id`
	- `gpt_id` (kun hvis kendt; ikke påkrævet for udstedelse)

	JWT header indeholder `kid` (fra `CONVERSATION_LOAD_PERMIT_KID`) og `alg=RS256`. Hvis signeringsnøglen ikke er konfigureret (`CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM` mangler), returneres `500 Permit signing not configured`.

### Chat-app auth flow
Conversation-load skal ske via en portal-signeret, kortlivet permit (JWT), som valideres server-side i chat-app'en.

1) **Frontend (iframe) – portal messaging og load-request**

	Frontend lytter efter message events fra den direkte parent (window.parent). Beskeder accepteres kun når afsenderens origin er tilladt: enten via en konfigureret allowlist (`VITE_PORTAL_ORIGINS`) eller ved at parent-origin “låses” ud fra browser hints (fx document.referrer / location.ancestorOrigins) og/eller første valide parent-besked.

	Når portalen vil have en samtale indlæst, sendes en besked i formatet `{ type: 'LOAD_CONVERSATION', version: 2, permit: '<jwt>' }`. Frontend videresender derefter permitten til backend for at hente samtalen.

	Derudover kan iframe’en sende statusbeskeder tilbage til parent (fx “ready”/“content loaded”), men alle udgående beskeder sendes kun til den kendte/låste parent-origin.

2) **Backend (Python) – permit-validering og DB-load**

	Conversation-load sker via POST `/api/conversations/load`, hvor permitten normalt kommer i Authorization: Bearer <permit> (og kan alternativt leveres i JSON body til lokal debug).

	Backend validerer permitten med RS256 og en konfigureret public key. Den tjekker alg, og validerer standard-claims som iss, aud og exp (og kan også håndhæve kid allowlist hvis konfigureret). Herefter udtrækkes `conversation_id` og `user_email`, og samtalen hentes fra databasen ved at scope opslaget på begge værdier.

3) **Embedding-begrænsning (headers)**
	Flowet understøttes af at applikationen kan sætte Content-Security-Policy: frame-ancestors <portal-origins>, så kun de forventede portal-origins kan embedde chat-app’en.

### Konfiguration (portal)
Portalens permit-udstedelse styres af env vars:
- `CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM` (påkrævet; RS256 private key PEM)
- `CONVERSATION_LOAD_PERMIT_ISSUER` (default `gpt-dashboard-portal`)
- `CONVERSATION_LOAD_PERMIT_AUDIENCE` (default `chat-app`)
- `CONVERSATION_LOAD_PERMIT_TTL_SECONDS` (default `60`)
- `CONVERSATION_LOAD_PERMIT_KID` (default `v1`)


### Oprettelse af RSA keypair med OpenSSL
Generér private key:
```shell
openssl genrsa -out permit_private.pem 2048
```

Extract public key (for chat-app):
```shell
openssl rsa -in permit_private.pem -pubout -out permit_public.pem
```

**Bemærk**: Portalen udsteder permits med **RS256**. Chat-app skal derfor verificere permit med den tilhørende **public key**. Efter rotation af keypair bør `CONVERSATION_LOAD_PERMIT_KID` opdateres til ny version. Der kan være nedetid ved idriftsættelse/synkronisering af nyt keypair, da løsningen pt. kun accepterer ét enkelt keypair id (ikke en liste).


## Udvikling

* Kørsel af Frontenden (Vue): ```cd vue && npm install && npm run dev```
* Kørsel af Bakcenden (Python): ```python flask/src/main.py```
* Kørsel af frontend + backend i docker: ```docker-compose up``` i top dir (backend på port 8080, frontend på port 3000)
* Bygge docker image: ```docker build -t ai-chat-portal .```
* Kør container ud fra det image man byggede: ```docker run -p 8080:8080 ai-chat-portal```
* Lint: ```flake8 python/src tests --count --ignore=E501,W503 --show-source --statistics```
* Unit tests: ``` pytest ```
