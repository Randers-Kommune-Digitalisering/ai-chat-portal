At skrive med en AI kan virke enkelt, men kvaliteten af det output, du
får, afhænger i høj grad af måden, du kommunikerer med AI'en. Det kaldes
prompting. Denne guide giver dig 2 velkendte strategier, der er
dokumenteret som effektive på tværs af moderne AI-løsninger. Når du har
læst den, vil du kunne mærke en tydelig forskel i kvaliteten af dine
resultater.

# Strategi 1: Framework-strategien

Denne strategi handler om at skrive en stærk prompt fra starten ved
hjælp af en fast struktur. Men hvorfor er struktur vigtig? AI-modeller
arbejder ikke som mennesker. De genererer svar baseret på sandsynlighed
og mønstre i data. Hvis din prompt er vag, har AI'en et enormt rum af
mulige svar og resultatet bliver ofte generisk eller irrelevant. Jo mere
præcist du indsnævrer rummet med kontekst og krav, desto bedre bliver
output.

En velkendt og effektiv struktur er: *Role → Task → Context →
Constraints → Output format*

## 1. Role (Rolle)

Definér, hvem AI skal være for at matche din opgave. Rollen styrer tone,
stil og perspektiv.

### Eksempler:

> Du er en IT-specialist, der arbejder med M365 og Copilot.

> Du er en kommunikationskonsulent med erfaring i den offentlige
    sektor.

## 2. Task (Opgave)

Beskriv klart, hvad AI skal gøre. Opgaven skal være konkret og
målrettet, så AI forstår præcis, hvad der skal leveres.

### Eksempler:

> Lav et talepapir til en præsentation om AI i Randers Kommune.

> Udarbejd et udkast til et internt nyhedsbrev om kommunalvalget i
    Randers Kommune.

## 3. Context (Kontekst)

Tilføj baggrund og detaljer, der gør opgaven entydig. Jo mere kontekst,
desto bedre output. Hvis du har mange detaljer, kan du strukturere dem i
punktform.

### Eksempler:

> Præsentationen skal bruges til et internt ledermøde om
    digitalisering i kommunal kontekst og har fokus på data etik.

> Nyhedsbrevet skal sendes til alle administrative medarbejdere i
    kommunen og fokusere på den nye borgmester fra SF.

## 4. Constraints (Begrænsninger)

Angiv krav til længde, tone, stil eller indhold. Tone er et stærkt greb
til at styre sproget: humoristisk, formel, venlig, professionel. Vælg
det der passer til situationen.

### Eksempler:

> Brug en formel og professionel tone og indsæt konkrete eksempler fra
    Randers Kommune

> Brug en venlig og informativ tone

## 5. Output format

Fortæl AI, hvordan svaret skal præsenteres. Det sikrer brugbarhed og
struktur.

### Eksempler:

> Besvar med PowerPoint-struktur med slide-titler og korte bullet
    points under hver titel.

> Besvar med færdig tekst på maks 300 ord med en klar overskrift og
    3 underafsnit (resultater, borgmester, frivillige).

## Eksempel på samlet prompt

Dårlig prompt:

> Giv mig nogle ideer til overskrifter til mit PowerPoint om AI.

Gode prompt (med struktur):

> Du er en IT-specialist, der arbejder med M365 og Copilot. Lav et
    talepapir til en præsentation om AI i Randers Kommune.
    Præsentationen skal bruges til et internt ledermøde om
    digitalisering i kommunal kontekst og har fokus på data etik. Brug
    en formel og professionel tone og indsæt konkrete eksempler fra
    Randers Kommune. Lever som en PowerPoint-struktur med slide-titler
    og korte bullet points under hver titel.

> Du er en kommunikationskonsulent med erfaring i den offentlige
    sektor. Udarbejd et udkast til et internt nyhedsbrev om
    kommunalvalget i Randers Kommune. Nyhedsbrevet skal sendes til alle
    administrative medarbejdere i kommunen og fokusere på den nye
    borgmester fra SF. Brug en venlig og informativ tone. Lever som en
    færdig tekst på maks 300 ord med en klar overskrift og 3 underafsnit
    (resultater, borgmester, frivillige).

# Strategi 2: Trinvis prompting

Denne strategi handler om processen. I stedet for at skrive én perfekt
prompt fra starten, arbejder du med AI i flere iterationer. Du starter
med en grundprompt og justerer output i trin baseret på feedback og nye
behov. Det er især nyttigt ved komplekse opgaver eller når du ikke
kender alle detaljer fra starten.

## Step 1: Start simpelt

**Prompt:**
> Lav et kort udkast til en mail om lønforhandlinger.

**AI-svar:**

> Emne: Lønforhandling
>
> Hej \[Navn\],
> 
> Jeg vil gerne tage en snak om min nuværende løn og mulighederne for
> justering. Hvornår passer det dig at mødes?
> 
> Venlig hilsen\
> \[Dit navn\]

## Step 2: Tilføj fokus

**Prompt:**
> Fokuser på mit seneste arbejde med kommunalvalget.

**AI-svar:**

> Emne: Lønforhandling
> 
> Hej \[Navn\],
> 
> Jeg vil gerne tage en snak om min nuværende løn og mulighederne for
> justering. Mit arbejde med kommunalvalget har krævet ekstra indsats og
> ansvar, og jeg synes, det er et godt tidspunkt at drøfte min værdi for
> organisationen. Hvornår passer det dig at mødes?
>
> Venlig hilsen\
> \[Dit navn\]

## Step 3: Udvid med detaljer

**Prompt:**
> Tilføj mine ansvarsområder indenfor nyhedsbreve og Intranettet.

**AI-svar:**

> Emne: Lønforhandling
>
> Hej \[Navn\],
>
> Jeg vil gerne tage en snak om min nuværende løn og mulighederne for
> justering. Mit arbejde med kommunalvalget, samt mine faste
> ansvarsområder med nyhedsbreve og vedligeholdelse af Intranettet, har
> krævet både strategisk og praktisk indsats. Jeg synes, det er et godt
> tidspunkt at drøfte min værdi for organisationen. Hvornår passer det dig
> at mødes?
> 
> Venlig hilsen\
> \[Dit navn\]

## Step 4: Juster tonen

**Prompt:**
"*Gør tonen lidt mere humoristisk.*"

**AI-svar:**

> Emne: Lønforhandling -- og lidt god stemning
> 
> Hej \[Navn\],
> 
> Jeg tænkte, det kunne være tid til en snak om min løn -- især efter
> kommunalvalget, hvor jeg har jongleret med deadlines, nyhedsbreve og
> Intranettet som en cirkusartist uden sikkerhedsnet. Skal vi finde et
> tidspunkt til at drøfte, hvordan vi kan få balance i regnskabet?
>
> Venlig hilsen\
> \[Dit navn\]

Trinvis prompting kan fortsætte, indtil du opnår den ønskede kvalitet.
Hvis AI'en misforstår din intention og gentagne gange bevæger sig i en
forkert retning, kan det være en fordel at starte en ny chat og justere
din tilgang.

# Strategi 3: Eksempelbaseret prompting

Denne strategi handler om at give AI ét eller flere eksempler, som den
kan bruge som reference til at skabe output i samme stil eller format.
Det er en effektiv metode, når du vil have AI til at skrive i din egen
tone, struktur eller følge en bestemt standard.

AI-modeller lærer mønstre fra eksempler. Når du giver et konkret
eksempel, reducerer du risikoen for generiske svar og får et resultat,
der ligger tættere på din ønskede stil. Nedenfor er de mest brugte
eksempelbaseret prompting metoder One-Shot prompting og Few-shot
Prompting

## One-shot prompting

Her giver du ét eksempel.

**Prompt:**
> Skriv en kort mail til min kollega om deres manglende svar på
> mødeindkaldelsen. Her er et eksempel på, hvordan jeg typisk skriver
> sådan en mail:
> 
> Hej \[Navn\],\
> Jeg vil lige høre, om du har haft tid til at kigge på mødeindkaldelsen?\
> Giv endelig besked, hvis der er noget, du er i tvivl om.\
> Bedste hilsner,\
> \[Dit navn\]

AI vil nu bruge eksemplet som reference for tone, længde og struktur.

## Few-shot prompting

Her giver du flere eksempler (typisk 2-5), så AI får endnu mere at lære
af.

**Prompt:**
> Skriv en mail til en kollega om manglende svar på mødeindkaldelsen. Her
> er to eksempler på, hvordan jeg typisk skriver:
> 
> Eksempel 1:
>
> Hej \[Navn\],\
> Jeg vil lige høre, om du har haft tid til at kigge på mødeindkaldelsen?\
> Giv endelig besked, hvis der er noget, du er i tvivl om.\
> Bedste hilsner,\
> \[Dit navn\]
>
> Eksempel 2:
> 
> Hej \[Navn\],\
> Jeg følger lige op på mødeindkaldelsen. Giv mig gerne en status, når du
> har mulighed.\
> Tak og god dag!\
> \[Dit navn\]

I praksis er uploading af dokumenter en form for eksempelbaseret
prompting. AI'erne arbejder med det på samme måde uagtet af om det er
fritekst eller et uploadede dokument.