At skrive med en AI kan virke enkelt, men kvaliteten af de svar, du får, afhænger i høj grad hvordan du kommunikerer med AI'en. Dette kaldes prompting.

Denne guide præsenterer velkendte strategier, som kan forbedre kvaliteten af de svar som AI giver dig. Læs den fulde guide på [Broen](https://broen.randers.dk/digitalisering/ai-univers/randers-prompting-guide/).

# Strategi 1: Framework-strategien

Denne strategi handler om at skrive en stærk prompt fra starten ved
hjælp af en fast struktur. 

En velkendt og effektiv struktur er:

**Rolle  → Opgave → Kontekst →
Begrænsninger → Formatering**

## 1. Rolle

Definér, hvem AI skal være for at matche din opgave. Rollen styrer tone,
stil og perspektiv.

### Eksempel:

> Du er en kommunikationskonsulent med erfaring i den offentlige
    sektor.

## 2. Opgave

Beskriv klart, hvad AI skal gøre. Opgaven skal være konkret og
målrettet, så AI forstår præcis, hvad der skal leveres.

### Eksempel:

> Udarbejd et udkast til et internt nyhedsbrev om kommunalvalget i
    Randers Kommune.

## 3. Kontekst

Tilføj baggrund og detaljer, der gør opgaven entydig. Jo mere kontekst,
desto bedre output. Hvis du har mange detaljer, kan du strukturere dem i
punktform.

### Eksempel:

> Nyhedsbrevet skal sendes til alle administrative medarbejdere i
    kommunen og fokusere på den nye borgmester fra SF.

## 4. Begrænsninger

Angiv krav til længde, tone, stil eller indhold. Tone er et stærkt greb
til at styre sproget: humoristisk, formel, venlig, professionel. Vælg
det der passer til situationen.

### Eksempel:

> Brug en venlig og informativ tone

## 5. Formatering

Fortæl AI, hvordan svaret skal præsenteres. Det sikrer brugbarhed og
struktur.

### Eksempel:

> Besvar med færdig tekst på maks 300 ord med en klar overskrift og
    3 underafsnit (resultater, borgmester, frivillige).

## Eksempel på samlet prompt

> Du er en kommunikationskonsulent med erfaring i den offentlige
    sektor. Udarbejd et udkast til et internt nyhedsbrev om
    kommunalvalget i Randers Kommune. Nyhedsbrevet skal sendes til alle
    administrative medarbejdere i kommunen og fokusere på den nye
    borgmester fra SF. Brug en venlig og informativ tone. Lever som en
    færdig tekst på maks 300 ord med en klar overskrift og 3 underafsnit
    (resultater, borgmester, frivillige).

# Strategi 2: Trinvis prompting

Denne strategi handler om processen. I stedet for at skrive én perfekt
prompt fra starten, arbejder du med AI i flere iterationer.

## Trin 1: Start simpelt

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

## Trin 2: Tilføj fokus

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

## Trin 3: Udvid med detaljer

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

## Trin 4: Juster tonen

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

## One-shot prompting

Her giver du ét eksempel.

**Prompt:**
> Skriv en kort mail til min kollega om deres manglende svar på
> mødeindkaldelsen. Her er et eksempel på, hvordan jeg typisk skriver
> sådan en mail [eksempel på din mail]

AI vil nu bruge eksemplet som reference for tone, længde og struktur.

## Few-shot prompting

Her giver du flere eksempler (typisk 2-5), så AI får endnu mere at lære
af.

**Prompt:**
> Skriv en mail til en kollega om manglende svar på mødeindkaldelsen. Her
> er to eksempler på, hvordan jeg typisk skriver: [Eksempel på mail 1] og [Eksempel på mail 2]

I praksis er uploading af dokumenter en form for eksempelbaseret
prompting. AI'erne arbejder med det på samme måde uagtet af om det er
fritekst eller et uploadede dokument.

# Tips & Tricks til dine strategier

Strategierne skal ses som overordnede måder at arbejde med sine prompts på. Denne sektion udvider nogle af strategierne med tips og tricks til hvordan man kan få mest ud af sine strategier.

## 1. De uddybende spørgsmål

En funktionalitet, som mange moderne AI-modeller har, er at afslutte hvert svar med et eller flere opfølgende spørgsmål. Det er dog ikke alle, der har dette indbygget, og derfor kan det være en god idé at sikre, at din AI stiller opfølgende spørgsmål. Disse skaber refleksion og understøtter det videre arbejde.

Indbyg nøgleord i rollen fra starten, der guider denne opførsel, f.eks.:

**Prompt:**
> Du er en vejledende kollega

> Du er en mentor

Alternativt kan du sikre det via kontekst eller outputformat, f.eks.:

**Prompt:**
> Du er en kommunikationsansvarlig, der skal udarbejde en pressemeddelelse. Stil løbende og uddybende spørgsmål til mig og udform din pressemeddelelse baseret på disse svar.

## 2. Gennemtving et grundigt svar

Som hastigheden på moderne AI bliver hurtigere og hurtigere, kan det nogle gange betale sig at gennemtvinge en mere grundig proces. Dette kan gøres ved at afslutte din prompt med instruktioner som:

**Prompt:**
> Tænk over dette skridt for skridt

> Gå dit svar igennem gradvist og rationalisér det

Dette sikrer, at AI'en ikke springer over vigtige mellemregninger eller nuancer.

## 3. Engelsk først – oversæt til dansk

Langt størstedelen af AI-modeller er trænet på engelske data, hvilket betyder, at de ofte er bedre til engelsk end dansk. Derfor kan det være en fordel at skrive din prompt på engelsk, selvom det endelige output skal være på dansk.

Lav det meste af arbejdet på engelsk, og afslut med en oversættelse til dansk, f.eks.:

**Prompt:**
> You're an administrative worker in Randers Municipality and you will help me produce a news story about our latest changes to AI.
