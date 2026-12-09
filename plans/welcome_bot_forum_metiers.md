# Plan — Bot d’accueil forum des métiers

Status : **brouillon v3** — décisions tranchées + socle scripts/host (Python 3.14 PC / 3.13 MaixCam).
Date : 2026-03-09

> `Agent.md`, `index.md` et `plans/` sont **commités** pour ne pas perdre le contexte au changement de PC.


## 1. Objectif

Accueillir des collégiens devant un écran, comprendre rapidement ce qu’ils cherchent, et les orienter vers le(s) stand(s) le(s) plus pertinent(s) du forum — expérience courte, visuelle, interactive, sans friction.

Contraintes fortes :

- Latence perçue faible (phrases très courtes à l’écran)
- Vision sur MaixCam2 (même Wi‑Fi) ; raisonnement sur LLM distant (LM Studio)
- **Filtre candidats local CPU typesafe** avant le LLM (3–5 stands max)
- Code Python SOLID ; dossier device dédié `maixcam/` + script de deploy racine
- Stands configurables + **pin sur image plan** ; trajets SVG plus tard
- Interaction **gestuelle / clic options** — pas de soft-keyboard
- Orientation écran configurable (portrait événement / landscape dev)

## 2. Ce qui est le plus efficace (recommandation)

| Couche | Rôle | Pourquoi |
|--------|------|----------|
| `maixcam/` sur MaixCam2 | Présence, proximité, geste 1–4, MJPEG | NPU ; pas de reload VLM |
| PC `welcomebot/` | FastAPI+HTMX, session, **filtre local**, LLM JSON, plan/pin | Maintenable, testable |
| LM Studio | Questions fun + copy + choix **parmi candidats seulement** | Gros modèle, JSON, thinking off |
| Decision engine CPU | Réduit  N stands → 3–5 candidats | Typesafe, local, pas de quack LLM sur le shortlist |

Éviter en v1 : VLM onboard dialogue, soft-keyboard, multi-sessions, trajets SVG (prévu v2 plan).

## 3. Architecture logique

```mermaid
flowchart LR
  subgraph device [maixcam/ sur MaixCam2]
    CAM[Caméra]
    YOLO[YOLO ± depth / pose]
    GEST[Hand gesture digits]
    API[Event + MJPEG API]
    CAM --> YOLO --> API
    CAM --> GEST --> API
  end

  subgraph host [welcomebot/ sur PC]
    BRIDGE[Vision bridge]
    SM[Session state machine]
    FILT[CandidateFilter CPU]
    LLM[LM Studio client]
    WEB[Web UI + plan pin]
    CFG[Stands + aliases + avatars]
    BRIDGE --> SM
    CFG --> FILT
    CFG --> SM
    SM --> FILT
    FILT --> LLM
    SM --> WEB
    BRIDGE --> WEB
  end

  API -->|Wi-Fi LAN| BRIDGE
  LLM -->|JSON parmi candidats| LMS[LM Studio]
  WEB --> SCREEN[Écran forum]
```

Deploy device : `.\Deploy-MaixCam.ps1` synchronise `maixcam/` → caméra (SSH).

## 4. Machine d’états session

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Engaged: personne proche stable N s
  Engaged --> Personalize: pioche alias/avatar
  Personalize --> Survey: choix gestuel 1..4
  Survey --> Survey: centres d'intérêt / matières / activités
  Survey --> Narrowing: CandidateFilter → 3..5 stands
  Narrowing --> Filtering: LLM questionne parmi candidats
  Filtering --> Filtering: choix 1..4
  Filtering --> Recommend: stand(s) + pin plan
  Recommend --> Filtering: préciser encore
  Recommend --> Idle: valider orientation
  Idle --> Idle: attract loop
  Engaged --> Idle: timeout absence
  Personalize --> Idle: timeout / Recommencer
  Survey --> Idle: timeout / Recommencer
  Filtering --> Idle: timeout / Recommencer
  Recommend --> Idle: timeout / Recommencer
```

### Règles de reset

1. Choix UI permanent **« Tout recommencer »**
2. Auto-reset si personne assez proche pendant `idle_timeout_sec`
3. Reset si distance > seuil engage pendant ce délai
4. Reset → mémoire vide + attract

## 5. Personnalisation (sans clavier)

Pas de soft-keyboard. Personnaliser via **listes curatées** + geste :

### Alias fun

- Fichier `config/fun_aliases.yaml` (liste figée, revue humaine)
- À chaque session : **tirage aléatoire de 3–4** alias
- Le LLM **ne génère pas** de prénoms → évite le quack / hors-sujet / inapproprié
- Exemples d’esprit : « Capitaine Croissant », « Pixel le Héroïque », « Chef Nugget »…

### Avatar (recommandé en complément ou alternative)

- `config/avatars.yaml` : id, label, asset (SVG/PNG simple)
- Même mécanique : 3–4 avatars tirés → choix gestuel
- L’avatar choisi s’affiche dans les bulles du fil (identité visuelle de la session)

Décision produit v2 : **avatar + alias fun optionnel** (deux micro-étapes) ou **une seule étape** « choisis ton avatar » avec un alias fun auto-assigné. Préférence plan : **1 étape** — 3–4 cartes avatar+alias déjà pairés (tirage), un geste = perso complète.

## 6. Questionnaire + filtre local + LLM

### 6.1 Idée Claude (retenue)

Petit questionnaire :

1. Centres d’intérêt
2. Matières préférées
3. Ce qu’ils aiment faire

Puis **filtre simple** → ne garder que **3 à 5 stands candidats**. Le LLM ne choisit / ne questionne **que** dans ce sous-ensemble.

### 6.2 Decision engine local « typesafe » (équivalent JEPA-friendly, CPU)

JEPA pur (prédiction latente multimodale) est overkill ici et peu pratique en CPU event. On vise le même esprit **représentation → décision bornée**, mais **typesafe et local** :

```mermaid
flowchart TB
  Q[Réponses survey typées]
  P[VisitorProfile TypedDict]
  E[Encodeur local CPU]
  S[StandEmbedding catalog]
  R[Ranker / scorer]
  K[Top 3..5 StandId]
  L[LLM JSON borné aux candidats]

  Q --> P --> E
  S --> R
  E --> R --> K --> L
```

**Couches concrètes (progressives)** :

| Couche | Impl | Rôle |
|--------|------|------|
| A — v1 | Scoring tags déterministe (`dict[str, float]`) sur profil typé | Zéro ML, 100 % testable |
| B — v1.5 | Embeddings CPU (`sentence-transformers` mini ou ONNX Runtime) stand.tags ↔ profil texte | Proche « JEPA light » similarité |
| C — plus tard | Petit encodeur ONNX custom si besoin | Toujours CPU, pas de cloud |

Contrats typesafe (1 type / fichier) :

- `VisitorProfile` — intérêts, matières, activités, alias_id, avatar_id
- `StandRecord` — id, tags, matières liées, map_pin…
- `CandidateSet` — `list[StandId]` taille 3–5
- `CandidateFilter` Protocol — `filter(profile, catalog) -> CandidateSet`

Le LLM reçoit **uniquement** `CandidateSet` + mémoire ; interdit d’inventer un stand hors liste.

### 6.3 Rôle du LLM après filtre

- Pose 0–2 questions de précision **sur les candidats**
- Rédige messages courts + options 3–4
- Remplit `recommended_stand_indexes` ⊂ candidats
- `recommendation_reason` une phrase

## 7. Flux utilisateur (happy path)

```mermaid
sequenceDiagram
  participant U as Visiteur
  participant UI as Écran web
  participant SM as Session
  participant FILT as CandidateFilter
  participant CAM as maixcam
  participant LLM as LM Studio

  Note over UI: Attract
  CAM-->>SM: presence + distance OK
  SM->>UI: 3-4 avatar+alias tirés
  U->>CAM: geste 2
  CAM-->>SM: digit=2
  SM->>UI: survey intérêts / matières / activités
  U->>CAM: gestes successifs
  SM->>FILT: VisitorProfile
  FILT-->>SM: candidats 3..5
  SM->>LLM: candidats + mémoire
  LLM-->>SM: question + options
  U->>CAM: geste
  LLM-->>SM: recommend + why
  SM->>UI: cartes stands + pin plan animé
  U->>UI: Valider / Préciser / Recommencer
```

## 8. IHM — principes

- Portrait : titre, chat bulles (+ avatar session), 3–4 options + pictos geste
- Mode d’emploi Idle ; « Recommencer » toujours dispo
- Preview caméra petite, coin
- **Plan salon** : image de fond + overlays stands
- Clic options = même event que geste (fallback souris, pas clavier texte)
- Orientation `portrait` | `landscape` via config

```mermaid
flowchart TB
  subgraph screen [Viewport]
    HDR[Titre forum]
    CHAT[Fil + avatar session]
    OPTS[3-4 options + pictos]
    MAP[Plan + pin animé]
    SIDE[Preview cam]
    HELP[Aide / Recommencer]
  end
  HDR --> CHAT --> OPTS
  MAP -.-> CHAT
  SIDE -.-> MAP
  HELP -.-> OPTS
```

## 9. Config stands + plan + pin

Fichier versionné (ex. `config/stands.yaml` + `config/floorplan.json`).

### Stand

- `id`, `index`, `title`, `short_pitch`
- `tags`, `subjects`, `activities` (pour le filtre local)
- `audience_notes`
- `visual` (couleur / icône)
- **`map_pin`** : coordonnées sur l’image plan

```yaml
floorplan:
  image: assets/floorplan.png
  # coordonnées normalisées 0..1 (indépendantes de la résolution affichée)
stands:
  - id: cuisine
    index: 0
    title: École de cuisine
    tags: [cuisine, creativite, manuel]
    subjects: [technologie, svt]
    activities: [creer, gouter, fabriquer]
    map_pin:
      x: 0.42
      y: 0.61
```

### Overlay IHM (recommandation)

- Zone stand : **halo / disque vert** semi-transparent centré sur `map_pin`
- **Pin style Google Maps** (pointeur) **rouge**, bounce / pulse CSS pour attirer l’œil
- Si plusieurs stands : pins multiples, focus animé sur le premier puis cross-fade

### Plus tard

- `routes/*.svg` ou paths dans le floorplan pour **trajet animé** bot → stand
- Même `map_pin` comme destination du path

## 10. Contrat JSON LLM

| Champ | Rôle |
|-------|------|
| `assistant_message` | Phrase très courte |
| `options` | 0–4 `{id,label,gesture_digit}` |
| `recommended_stand_indexes` | ⊂ candidats |
| `recommendation_reason` | Mini « pourquoi » |
| `session_action` | `ask` \| `recommend` \| `done` |
| `confidence` | 0–1 debug |

Boot client LLM : modèle chargé → sinon load ; JSON on ; thinking off ; timeout + retry.

## 11. Vision MaixCam2 (`maixcam/`)

Code device **uniquement** sous `maixcam/` (pas mélangé à l’hôte).

### Présence

- **Tranché** : YOLO + depth (ROI face écran)
- Pose en secours / enrichissement plus tard
- Dual modèle ou multiplex (gesture seulement hors Idle)

### Gestes

Digits **1–4**, personne la plus proche, debounce. Pas d’autre modalité texte.

### Preview

MJPEG brut ; overlays côté IHM hôte.

### Deploy

`Deploy-MaixCam.ps1` à la racine WelcomeBot :

- Source : `maixcam/`
- Cible : host SSH (`WELCOMEBOT_CAM_HOST` / user)
- Sync fichiers + option restart app / init.d
- Pas d’IP/token en dur dans le script

## 12. Modularité code

```mermaid
flowchart TB
  CR[composition_root]
  CR --> SM[SessionService]
  CR --> VC[VisionEventPort]
  CR --> CF[CandidateFilterPort]
  CR --> LP[LlmPort]
  CR --> SC[StandsCatalog]
  CR --> UI[WebApp]

  SM --> VC
  SM --> CF
  SM --> LP
  SM --> SC
```

| Zone | Path |
|------|------|
| Hôte | `welcomebot/` |
| Device | `maixcam/` |
| Config | `config/` |
| Deploy cam | `Deploy-MaixCam.ps1` |
| Tests | `tests/` (+ fakes) ; guardrails sur `welcomebot/` **et** `maixcam/` |

## 13. Phases d’implémentation

### Phase 0 — Socle

- [x] CodingSkills, Agent, index, plans, gitignore
- [x] Scripts `0_setup` / `1_start_app` / `run_tests` + `scripts/common`
- [x] `maixcam/` + `Deploy-MaixCam.ps1` (scp atomique)
- [x] Package `welcomebot/` FastAPI+HTMX + loaders + tests
- [x] Config démo `stands.yaml` / `personas.yaml`

### Phase 1 — IHM attract + config + plan pin

- Enrichir attract, floorplan + pin CSS animé
- Tirage 3–4 personas pairés
- Simu présence / clics (pas caméra)

### Phase 2 — Survey + CandidateFilter + LLM borné

- Profil typé, filtre tags (couche A), LLM JSON sur candidats
- State machine complète + mémoire
- Fakes filtre + LLM

### Phase 3 — Pont `maixcam` présence + deploy réel

- Events distance, idle timeout, MJPEG
- Durcir `Deploy-MaixCam.ps1`

### Phase 4 — Gestes 1–4

- Classifier + debounce + pictos
- Clic fallback conservé

### Phase 5 — Embeddings CPU (couche B) + polish

- ONNX / mini ST si le filtre tags ne suffit pas
- Trajets SVG, pack portable hôte

## 14. Risques et mitigations

| Risque | Mitigation |
|--------|------------|
| LLM invente stands / prénoms | Candidats bornés + listes curatées |
| Latence LLM | Thinking off, JSON, peu de tours |
| JEPA trop lourd | Couche A tags d’abord ; embeddings CPU ensuite |
| FPS cam dual modèle | Multiplex ; gesture hors Idle |
| Geste faux | Debounce + clic option |
| Secrets / IP cam | `.env` only |
| Deploy brick boot | Autostart seulement après deploy healthy |

## 15. Idées UX retenues / ajustées

1. Attract animé + pictos geste
2. **Avatar+alias fun tirés** (listes fixes) — sourire, zéro clavier
3. Survey intérêts / matières / activités
4. Pin plan vert + pointeur rouge bounce
5. Duo de stands si scores proches
6. Fiche accompagnateur plus tard
7. Simu `VisionEventPort` fake pour dev IHM
8. ~~Soft-keyboard prénom~~ — **non**

## 16. Hors scope v1

- Soft-keyboard / saisie libre
- JEPA full / training lourd
- Trajets SVG animés (préparé via `map_pin`)
- VLM dialogue onboard
- Stockage images mineurs

## 17. Décisions tranchées

1. **Présence proto** : YOLO depth
2. **Stack web** : FastAPI + HTMX ; scripts racine `0_setup.ps1`, `1_start_app.ps1`, `run_tests.ps1` (venv + env)
3. **Perso** : cartes **avatar + alias déjà pairés** (1 geste)
4. **Seed stands** : fichier démo `config/stands.yaml` (+ `personas.yaml`) pour simuler tant que la liste salon n’est pas finale — ce n’est pas la prod, juste un jeu de données ajustable

---

Gate : `.\run_tests.ps1` · Device sync : `.\Deploy-MaixCam.ps1`
