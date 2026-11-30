# AGENTS.md — system-design-mastery

Entry point for every AI coding tool working in this repo. Read it fully before doing anything.
`PLAN.md` is the source of truth for scope, chapter list and chapter template.

## 0. Which rules apply here

This repo is a **learning resource**, not an application. It overrides the parent `Mannie Tech/AGENTS.md` as follows:

- **Do NOT apply:** the backend gate / `docs/STATE.md`, API contracts, controller→service→repository layering, auth/CORS/rate-limit/CSRF checklists, frontend design rules, ADR templates. There is no backend, no API, no database and no frontend here.
- **Still apply:** never claim something works unless you ran it; don't invent packages, APIs or facts; ask before big decisions; never commit secrets.
- **"No mock data" is reinterpreted:** demos *simulate* systems (fake servers, generated keys, synthetic requests) — that is the point of a teaching demo. Simulations must be clearly labelled as simulations in code and output. What is forbidden: hardcoded or fabricated demo **output**. Every number a demo prints must be computed by actually running the code.

## 1. Prime directives (never violate)

1. **Standard library only.** Python 3.11+. No `pip install`, no `requirements.txt`. If a chapter seems to need a dependency, stop and ask.
2. **Zero-setup runs.** From a chapter folder, `python demo.py` and `python -m unittest` must work on a fresh machine (macOS, Linux, Windows).
3. **Readable over clever.** Implementation ≈150 lines max per chapter. A junior developer must be able to follow it in one sitting.
4. **Explain the why.** Comment every non-obvious line with *why*, not *what*. Define every term the first time it appears (code and README).
5. **No invented facts.** Claims in "How it's done in production" (e.g. how Redis, DynamoDB, Nginx, Stripe do something) must be accurate and linked to a source in "Go further". If unsure, say "unsure" and leave it out — never guess.
6. **Run it before claiming it.** After any change, run the chapter's demo and tests and paste the real output.

## 2. Chapter structure (fixed — see PLAN.md §4)

```
NN-chapter-name/
├── README.md        # the lesson, following the PLAN.md outline exactly
├── <name>.py        # implementation
├── demo.py          # visible, self-explanatory terminal output
└── test_<name>.py   # unittest
```

- Folder names: two-digit number + kebab-case (`03-consistent-hashing`).
- `demo.py` imports from `<name>.py`; it never re-implements the logic.
- Demos must be deterministic: seed any randomness (`random.seed(42)`) so output matches the README.
- No sleeps longer than needed to make an effect visible; a demo finishes in under ~10 seconds.
- Chapters may reuse earlier chapters only by importing them (e.g. 05 imports 02's LRU cache) — never by copy-paste.

## 3. Code style

- Type hints on all public functions and classes. Small functions, descriptive names, no single-letter names except loop indices.
- No global mutable state; classes take their configuration in `__init__`.
- Errors: raise built-in exceptions (`ValueError`, `KeyError`) with clear messages; never swallow exceptions.
- Formatting: PEP 8, 4-space indent, max line length 100.
- Tests cover: the happy path, edge cases (empty, capacity 0/1, boundaries), and the property the chapter teaches (e.g. "adding a node moves ~1/N keys").

## 4. Writing style (READMEs)

- Plain English, short sentences, second person ("you"). Audience: a junior developer who is smart but new to the topic.
- Lead with the problem, then the idea, then the code. Diagrams before walls of text.
- Show real `demo.py` output in the README — copied from an actual run, never typed by hand.
- No hype words ("blazing", "revolutionary"), no emoji in headings.

## 5. How you (the AI) should work

- Work on **one chapter at a time**. Don't touch other chapters unless the task says so.
- Before coding, state your plan in 3–6 lines. After, state exactly what you ran and the real results.
- Make the smallest change that fully solves the task; match the existing chapters' patterns.
- The owner is a student developer: explain non-obvious decisions in one or two sentences so they learn.
- If a request conflicts with this file or PLAN.md, say so and ask. Don't silently break the rule.
- Don't add chapters, rename folders, or change the chapter template without asking.

## 6. Definition of done (per chapter)

A chapter is done only when all of these are true:

- [ ] Folder matches the structure in §2.
- [ ] `python demo.py` runs with zero setup and the output *shows* the concept working.
- [ ] `python -m unittest` passes.
- [ ] Implementation ≈150 lines or less, commented per §1.4.
- [ ] README follows the PLAN.md outline, includes one diagram (SVG in `/assets`) and real demo output.
- [ ] "How it's done in production" claims are sourced in "Go further".
- [ ] Main README chapter table updated (status ✅).

Anything less is "in progress".
