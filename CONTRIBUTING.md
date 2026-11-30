# Contributing to system-design-mastery

Thank you for helping make system design practical and runnable. Every chapter in this repo follows a strict, simple format so readers always know what to expect.

## Core rules

1. **Python 3.11+ standard library only.** No `pip install`, no third-party packages. `python demo.py` and `python -m unittest` must work out of the box.
2. **Keep it small.** Aim for ~150 lines or less in the implementation file so a developer can read it in one sitting.
3. **Explain the *why*.** Comment non-obvious lines with *why* they exist, not *what* the syntax does. Define every technical term the first time it appears.
4. **Deterministic demos.** Seed any randomness (for example `random.seed(42)`) so `demo.py` produces consistent output that matches the chapter `README.md`.
5. **Accurate production notes.** Only cite real-world system behavior (Redis, Nginx, DynamoDB, etc.) that you can back up with a link in the **Go further** section.

## Chapter structure

Every chapter lives in a numbered kebab-case folder (`NN-chapter-name/`) and contains exactly four files:

```text
NN-chapter-name/
├── README.md          # lesson following the template below
├── <name>.py          # core implementation (~150 lines)
├── demo.py            # runnable terminal demo importing <name>.py
└── test_<name>.py     # unittest suite covering happy path, edge cases, and core property
```

### Chapter README outline

```markdown
# NN · Chapter Name

> One-sentence summary of what this solves.

## The problem
## How it works
## The code
## Run it
## Trade-offs
## How it's done in production
## Interview angle
## Go further
```

## Submitting a pull request

1. Fork the repository and create a branch from `main`.
2. Run `python demo.py` and `python -m unittest` inside the chapter folder and confirm both pass.
3. Paste the real terminal output of `demo.py` into the chapter's `README.md`.
4. Open a pull request describing what you added or changed.
