# Contributing to sorocov-web

sorocov-web is part of the [Stellar Wave](https://www.drips.network/wave/stellar) program on Drips, together with the [sorocov](https://github.com/sorocov-labs/sorocov) CLI. The work is split into five modules, and every task is a scoped issue in [ISSUES.md](ISSUES.md).

Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

You need Node 22.18 or later (the smoke test imports TypeScript directly).

```sh
git clone https://github.com/<you>/sorocov-web && cd sorocov-web
npm ci --ignore-scripts
npm run dev
```

Before you push:

```sh
npm run build    # typecheck + bundle
npm run smoke    # must print four "ok" lines
```

**Always install with `--ignore-scripts`.** This repository never needs install hooks, and the malware guard rejects any `preinstall`/`postinstall`/`prepare` script.

## Claiming an issue

1. Pick an open issue from [ISSUES.md](ISSUES.md) or the [issue list](https://github.com/sorocov-labs/sorocov-web/issues). New here? Look for [`good first issue`](https://github.com/sorocov-labs/sorocov-web/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
2. **Comment on it to claim it, and wait until you are assigned** before you start. Unassigned PRs may be closed so that two people don't do the same work.
3. Open **one PR per issue**, with `Closes #N` in the description, and a screenshot for any visible change.

## Module map

| Module | Paths | Label |
|---|---|---|
| 1 — Data | `web/src/coverage.ts` | `module:data` |
| 2 — Views | `web/src/render.ts`, `web/src/style.css`, `web/index.html` | `module:views` |
| 3 — Compare | the native vs WASM view (`compare` in `coverage.ts`, `compareView` in `render.ts`) | `module:compare` |
| 4 — Inputs | `web/src/main.ts`: how files and URLs get into the page | `module:inputs` |
| 5 — DX, CI & docs | `docs/`, `fixtures/`, `scripts/`, `.github/` | `module:dx` |

Start PR titles with the module: `views: ...`, `data: ...`.

## Rules

- **Agree with the CLI.** `coverage.ts` mirrors `src/report.rs` in sorocov. If you change how coverage is computed, the same change belongs in the CLI (or the PR explains why not), and `npm run smoke` must still pass.
- **No HTML from files.** Paths, source code and function names come from user files. Build elements with `textContent`, never `innerHTML`.
- **Nothing leaves the browser** unless the user asks for it (for example a URL they typed). No analytics, no third-party scripts or fonts.
- **No new runtime dependencies** without discussing it in the issue first. The page is one small bundle.

## Updating the example fixture

`fixtures/example/` comes from sorocov's `examples/` workspace: the coverage map, `events.jsonl` (with the last call of each test taken from its snapshot), `wasm.lcov` from `sorocov report --format lcov`, and the contract source. Absolute paths are made relative. Regenerate all four together.
