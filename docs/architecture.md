# domyeon-ai — System Design

Status: **draft for review**. Nothing here is final until the open decisions (section 12) are settled.

---

## 1. Purpose and scope

domyeon-ai turns a building's size, a list of required rooms, notes and reference images into a
**concept floor plan** (도면). It checks every plan against geometric, practical and Korean
regulatory rules, explains each problem in plain words, and lets the user revise the plan by
editing it directly or by describing the change in words. A separate tool scans room photos and
gives interior design recommendations.

**Goals**

- A plan is never shown as "OK" unless the deterministic checks pass. AI proposes; rules decide.
- Every plan is reproducible: same input + same revision = same drawing.
- Output looks and reads like a real drawing sheet: scale, dimensions, title block, revision marks.
- Usable later on real projects, after review by a licensed architect (건축사).

**Non-goals (for now)**

- Not a permit drawing set. No structural, electrical, plumbing or HVAC design.
- No multiple floors, no non-rectangular rooms, no sloped sites (first version).
- Not a general CAD program. It is a **plan editor** for rooms (and later doors and windows);
  anything beyond that is done in CAD after DXF export.

---

## 2. Users and main use cases

| User | Wants |
| --- | --- |
| Interior and construction professionals in Korea (primary) | Quickly turn a client's wishes or a site measurement (실측) into a clean plan, show options to the client, export DXF to continue in CAD. |
| Home owners (secondary) | Explore layouts and bring a clear brief to a professional. |

Use cases, in priority order:

1. **Describe and generate**: enter building size and rooms → get one or more checked layouts.
2. **Review**: see every problem on the drawing and in a list, with the rule that caused it.
3. **Revise**: move/resize rooms, or write a change request ("make the kitchen bigger") → new revision.
4. **Export**: PNG/PDF drawing sheet, DXF for CAD, JSON for the project itself.
5. **Room scan**: upload photos of an existing room → layout and style recommendations.
6. **Reference images**: upload a sketch or a plan you like → used as guidance for generation.

---

## 3. Core concepts (business logic)

The most important design decision: **what the user wants**, **a proposed solution** and **the
rules** are three separate things. Today they are mixed (a JSON file holds the final room
positions). Separating them is what makes AI generation, retries and revisions possible.

```mermaid
classDiagram
    Project "1" --> "1" Brief
    Project "1" --> "*" Revision
    Brief "1" --> "1" Envelope
    Brief "1" --> "0..1" Site
    Brief "1" --> "*" RoomRequirement
    Brief "1" --> "*" Asset : reference images
    Revision "1" --> "1" Layout
    Revision "1" --> "*" Issue
    Layout "1" --> "*" PlacedRoom
    Layout "1" --> "*" Opening : doors, windows (stage 6)
    PlacedRoom --> RoomRequirement : fulfils
    Issue --> Rule
```

### 3.1 Brief — what the user wants (input)

| Concept | Fields | Notes |
| --- | --- | --- |
| **Site** (대지) | lot width, lot depth, north direction, zoning (용도지역), coverage ratio limit (건폐율), floor area ratio limit (용적률), setbacks | Optional at first. Needed for regulatory checks. |
| **Envelope** | building width, depth, exterior wall thickness, interior wall thickness, position on lot | One floor, rectangular. |
| **RoomRequirement** | id, type, name, count, min area, min short side, needs exterior wall (for windows), wanted neighbours | Type is a fixed list: living, kitchen, dining, bedroom, bathroom, entrance (현관), utility (다용도실), storage, dress room, corridor. |
| **Notes** | free text | Passed to the AI; never checked by rules. |
| **Asset** | uploaded image + purpose (reference plan, sketch, room photo) | Stored on disk; EXIF/GPS removed on upload. |

### 3.2 Layout — one proposed solution

| Concept | Fields |
| --- | --- |
| **PlacedRoom** | requirement id, name, type, rectangle (x, y, width, depth) |
| **Opening** (stage 6) | kind (door/window), wall it sits on, offset, width, swing |

### 3.3 Revision — history of a project

Every change creates a new revision; nothing is overwritten.

| Field | Meaning |
| --- | --- |
| number | 1, 2, 3… shown in the title block |
| parent | revision it came from |
| source | `manual`, `generated`, `change_request`, `edit` |
| request | the user's words, if any |
| layout | the full layout of this revision |
| issues | check results at the time it was saved |
| changed rooms | used to draw red revision clouds on the sheet |

### 3.4 Rule and Issue — checks

A **rule** is a small pure function with an id, a category and a source (where the rule comes from).
It reads a brief + layout and returns **issues**.

| Issue field | Example |
| --- | --- |
| rule id | `geometry.overlap` |
| severity | `error` (plan is invalid), `warning` (allowed but poor), `info` |
| rooms | `["kitchen", "living"]` |
| message | "Living room and Kitchen overlap by 2.25 m²" |
| value / limit | 2.25 / 0 |

A layout is **valid** when it has no `error` issues.

---

## 4. Rules catalogue

All numeric limits live in a config file (`rules.toml` or similar), **not in code**, so an architect
can review and change them. Korean regulatory values must be verified by a licensed architect
before real use; the sources below are starting points, not legal advice.

| Category | Rule | Severity | Stage |
| --- | --- | --- | --- |
| Geometry | Room inside the building | error | 2 |
| Geometry | Rooms do not overlap (shared walls are fine) | error | 2 |
| Geometry | No unused gaps larger than X m² (whole envelope is used) | warning | 2 |
| Geometry | Positions/sizes snap to a grid (e.g. 100 mm) | warning | 2 |
| Program | Every required room is placed, with the right count | error | 2 |
| Size | Room area ≥ minimum for its type | error | 2 |
| Size | Short side ≥ minimum for its type (no 1 m wide bedrooms) | error | 2 |
| Size | Aspect ratio not too long and thin | warning | 2 |
| Light | Rooms that need windows touch an exterior wall | error | 2 |
| Access | Every room reachable from the entrance without passing through a bedroom or bathroom | error | 6 |
| Access | Bathroom not entered only through a bedroom (unless en-suite) | warning | 6 |
| Adjacency | Wanted neighbours share a wall (kitchen–dining, entrance–living) | warning | 2 |
| Regulation (KR) | Building coverage (건폐율) ≤ zoning limit | error | later |
| Regulation (KR) | Floor area ratio (용적률) ≤ zoning limit | error | later |
| Regulation (KR) | North-boundary sunlight setback (정북방향 일조 이격) | error | later |
| Regulation (KR) | Living-room window area ≥ share of floor area (채광) | warning | 6 |

Room-size minimums for houses are mostly **design guidance, not law**; the defaults will be
marked as such.

---

## 5. Units, coordinates and area

- All lengths are **integer millimetres**. No floats in the domain model; area is computed.
- As on Korean drawings, a **plain number means millimetres** (`3600`, `10,000`). Other units can be
  written: `4.5m`, `4.5미터`, `350cm`. A plain number below 100 is refused with a hint, because it is
  almost always metres typed without a unit.
- Dimensions on drawings are written in millimetres without a unit (`10,000`).
- Origin at the building's bottom-left exterior corner, x to the right, y up (north up by default).
- **Wall thickness** — decision needed (section 12). Today rooms are zero-thickness rectangles.
  Real Korean plans measure area by **wall centre line** (벽체 중심선). Proposal: rooms are stored
  by their centre-line rectangles; walls are drawn with thickness around those lines; areas are
  reported by centre line, which matches how 전용면적 is normally calculated.
- Areas shown in **㎡ and 평** (1평 = 400/121 ≈ 3.3058㎡), e.g. `27.0㎡ (8.2평)`, because quotes and
  conversations in Korea use 평.

---

## 6. AI design

### 6.1 Principle

The AI is a **proposal engine**, never the source of truth.

- It receives the brief + rules as text and returns **structured JSON** matching a Pydantic schema
  (Claude API structured outputs).
- Its output is parsed by Pydantic, then checked by the same rules as a hand-made plan.
- If checks fail, the issues are sent back and it tries again.

### 6.1a Provider: Claude API

| Topic | Choice |
| --- | --- |
| SDK | Official `anthropic` Python package. No raw HTTP calls. |
| Model | `claude-opus-5-5` by default, set in config so it can be changed without code changes. A cheaper model (`claude-sonnet-5-5`, `claude-haiku-5-5`) only if we decide to after measuring quality. |
| Structured output | `client.messages.parse()` with our Pydantic response models (`LayoutProposal`, `EditPlan`, `RoomAnalysis`). The API constrains the answer to the schema; Pydantic validates it again on our side. |
| Thinking / effort | Thinking is always on for this model. We set `output_config.effort` explicitly per task (its default is `medium`): `high` for layout generation, `medium` for change requests, `medium` for room scan. To be tuned by measuring. |
| Images | Room photos and reference plans are sent as base64 image blocks in the same request as the text. Images are resized before sending (smaller = cheaper, enough detail for a room). |
| Caching | The system prompt (role, rules, output format) never changes between requests, so it is marked for prompt caching; the brief and the issues go after it. Retries then pay much less for the repeated part. |
| Network errors | The SDK already retries rate limits and connection errors (`max_retries`). Our own loop only handles *bad layouts*, not network failures. |
| Refusals | Check `stop_reason` before reading the answer; a `refusal` or `max_tokens` stop is treated as a failed attempt with a clear message. |
| Cost control | Max attempts per request, `max_tokens` per call, token usage from each response logged and summed per project, optional daily budget in config. |
| Credentials | `ANTHROPIC_API_KEY` in `.env` (never committed), or `ant auth login` on a development machine. |

### 6.2 Generation loop (stage 4)

```mermaid
flowchart LR
    B[Brief] --> P[Build prompt]
    P --> G[Claude API]
    G --> V{Valid JSON?}
    V -- no --> P
    V -- yes --> C[Run rules]
    C --> E{Errors?}
    E -- yes, tries left --> F[Add issues to prompt] --> G
    E -- no --> S[Save revision]
    E -- yes, no tries left --> K[Save best attempt, show issues]
```

- Max attempts, timeout and cost limit are settings.
- Candidates are ranked: fewer errors → fewer warnings → closer to wanted areas.
- Optionally generate 2–3 candidates in parallel and let the user pick.
- Fallback idea (later): a simple deterministic layout solver for when the AI fails, which also
  makes the project usable without an API key.

### 6.3 Change requests (stage 5)

The AI does **not** redraw the plan. It translates words into a list of **edit operations**:

`move(room, dx, dy)`, `resize(room, side, amount)`, `swap(a, b)`, `add_room(...)`, `remove_room(id)`, `rename(...)`

The edits are applied by normal code, checked, and saved as a new revision with red revision
clouds on the changed rooms. This keeps changes small, explainable and testable.

### 6.4 Room scan (stage 5)

- Input: 1–5 photos of one room + **one known dimension** (e.g. door width or a wall length),
  because photos alone cannot give reliable sizes.
- Output (structured): estimated size with a confidence level, windows/doors seen, current style,
  problems noticed (light, storage, circulation).
- Recommendations grouped by: layout, furniture, lighting, colour, materials — each with a
  short reason. Sizes from photos are always marked as estimates.

### 6.5 Testability

All AI calls go through one interface (`LayoutProposer`, `EditInterpreter`, `RoomAnalyzer`).
Tests use a fake implementation, so the test suite never calls the network or costs money.

---

## 7. Architecture

### 7.1 Layers

```mermaid
flowchart TB
    UI[Interfaces: CLI, Web UI] --> S[Services: generate, revise, scan, export]
    S --> D[Domain: models, geometry, rules]
    S --> A[Adapters: Claude API, renderers, storage]
    A --> D
```

**Dependency rule:** arrows point inward only. The domain imports nothing from services,
adapters or UI, and has no I/O. This is what keeps the business logic easy to test and lets
the UI change (CLI → NiceGUI → something else) without touching it.

### 7.2 Package layout (target)

```
domyeon/
  domain/        models.py, geometry.py, units.py      — pure, no I/O
  rules/         registry.py, geometry.py, sizes.py,
                 program.py, access.py, regulations_kr.py, defaults.toml
  services/      generate.py, revise.py, scan.py, export.py
  ai/            base.py (interfaces), claude.py, prompts.py, fake.py
  render/        sheet.py (title block, frame), plan.py, dxf.py
  storage/       projects.py
  web/           app.py, theme.py, pages/home.py, pages/studio.py, pages/scan.py
  config.py      settings from .env
main.py          CLI
tests/           mirrors the package layout
```

We move there **gradually**, one small step at a time; no big rewrite.

### 7.3 Storage

- First version: a **project folder** per project — `project.json` (brief), `revisions/001.json`,
  `assets/`. Human-readable, easy to diff, no database to install.
- Later, if the app is hosted for several users: SQLite (then PostgreSQL) behind the same
  `storage` interface, and files in object storage.
- Every file has a `schema_version` so old projects can be upgraded.

### 7.4 Configuration and secrets

- `config.py` reads settings from environment / `.env` (`ANTHROPIC_API_KEY`, model name, effort, max tries,
  cost limit). `.env` is git-ignored; `.env.example` is committed with empty values.

---

## 8. Rendering

- One renderer core draws a **sheet**: frame, plan at a fixed scale (1:100 or 1:50 on A3), dimension
  chains, room labels (name, m², 평), north arrow, title block (project, revision, date, scale,
  "concept only — not for construction"), and red revision clouds.
- The plan is drawn as **SVG** first: the web editor needs clickable shapes, and SVG stays sharp
  at any zoom. PNG and PDF are made from the same SVG, so every output looks the same.
- Output formats: SVG for the web screen, PNG/PDF for sharing and printing,
  DXF with named layers (`WALL`, `ROOM-NAME`, `DIM`, `DOOR`, `WINDOW`) for CAD.
- Style follows the design sheet: white paper, dark blue ink, red revision marks.

---

## 9. Web UI (stage 3)

Three screens from the mockups: **Home** (projects, new project), **Studio** (brief form on one
side, drawing + issues list on the other, revision history), **Room scan**. The UI only calls
services; it holds no business logic. Framework: **NiceGUI**, because it can show an SVG drawing
and send mouse clicks and drags to Python code.

### 9.1 Manual plan editor (Studio)

The user can edit any plan by hand, whether they drew it or the AI generated it.

- Select a room by clicking it; drag it to move, drag a wall to resize.
- Type exact sizes in a side panel (width 3,600, depth 4,200).
- Snap to a 100 mm grid and to nearby walls.
- Add, delete and rename rooms; undo and redo.
- Checks run after every change: rooms with problems turn red, the issue list updates.

Every edit — a drag, a typed size or an AI change request — becomes the same small **edit
operation** (section 6.3). It is applied by the same code, checked by the same rules and saved as
a new revision. Undo steps back one operation.

**Risk to test first:** in NiceGUI every mouse move goes to the Python server and back, so dragging
may feel slow. Before building the Studio screen we build a tiny test with one draggable
rectangle. If it is slow, we show a light outline while dragging and apply the edit on release.

---

## 10. Quality

| Area | Choice |
| --- | --- |
| Tests | pytest; domain and rules fully unit-tested; services with fake AI; a few rendering smoke tests |
| Types | type hints everywhere; mypy or pyright in strict mode for `domain/` and `rules/` |
| Style | ruff (lint + format) |
| CI | GitHub Actions: lint, type check, tests on every push and PR |
| Examples | `examples/` holds valid and deliberately broken briefs, used by tests |

---

## 11. Security and privacy

- API keys only in `.env`; never logged.
- Uploaded photos may show the inside of someone's home: strip EXIF (GPS), keep them local by
  default, delete with the project.
- AI cost and rate limits enforced in code, not only in the Claude Console.
- Every exported drawing carries the "concept only" note.

---

## 12. Open decisions

| # | Decision | Recommendation |
| --- | --- | --- |
| 1 | Primary user | **Decided: Korean interior and construction professionals**; home owners second. |
| 2 | Korea-only rules, or country-neutral with a Korean rule pack? | Neutral core + `regulations_kr` pack. |
| 3 | Wall thickness and how area is measured | Centre-line rooms, walls drawn with thickness, area by centre line. |
| 4 | Input of the brief: requirements only, or also fixed room positions? | Both: a brief can pin some rooms and leave the rest to the generator. |
| 5 | Pydantic for the domain models (replacing dataclasses) | Yes: validation, JSON schema for the Claude API, and file versioning in one place. |
| 6 | Storage | Project folders with JSON first. |
| 7 | Local app or hosted multi-user app | Local single-user first; hosting in stage 7. |
| 8 | UI framework | **Decided: NiceGUI** (needed for the manual editor). |
| 9 | Language of the UI and drawings | **Decided: Korean.** Code, comments and README stay in English. |
| 10 | Deterministic layout solver as fallback to AI | Later, after stage 4 shows how reliable the AI is. |

---

## 13. Revised roadmap

1. ~~Draw from JSON~~ (done)
2. **Foundations and checks**
   1. Pydantic models, split into Brief / Layout (with schema version)
   2. Rule registry + Issue model; geometry rules (inside, overlap) — first version written, waiting for review
   3. Program and size rules (required rooms present, min area, min short side, exterior wall)
   4. Rule limits in a config file
   5. Wall thickness and centre-line area (if decision 3 is accepted)
   6. Drawing sheet: title block, scale, issues highlighted on the plan
   7. ruff, type checking, GitHub Actions CI
3. Web UI (Home, Studio)
   1. Drag test: one draggable rectangle in NiceGUI, to check the editor will feel smooth
   2. SVG plan renderer
   3. Home and Studio screens with the manual editor
4. AI generation with retry loop
5. Change requests, revisions, reference images, room scan
6. Doors, windows, access rules, DXF
7. Project storage polish, deploy, README
