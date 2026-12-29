# Issues

50 scoped issues, grouped by module and tagged **trivial** / **medium** / **high** by implementation effort, not importance.

Every issue says what is true today (naming real files and functions in this repository), what to change, and how a reviewer knows it is done.

**All of them are filed as [GitHub issues](https://github.com/sorocov-labs/sorocov-web/issues) with the same numbers.** This file is the readable index; claiming, assignment and discussion happen on GitHub. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Where to start

New here? These are small and have an obvious finished state: [#1](https://github.com/sorocov-labs/sorocov-web/issues/1), [#2](https://github.com/sorocov-labs/sorocov-web/issues/2), [#11](https://github.com/sorocov-labs/sorocov-web/issues/11), [#12](https://github.com/sorocov-labs/sorocov-web/issues/12), [#21](https://github.com/sorocov-labs/sorocov-web/issues/21), [#32](https://github.com/sorocov-labs/sorocov-web/issues/32), [#33](https://github.com/sorocov-labs/sorocov-web/issues/33), [#41](https://github.com/sorocov-labs/sorocov-web/issues/41), [#42](https://github.com/sorocov-labs/sorocov-web/issues/42).

Biggest impact: **#31** (load coverage straight from a GitHub Actions artifact), **#22** (native vs WASM gap report) and **#32** (drag and drop).

| Module | Issues | trivial | medium | high |
|---|---|---|---|---|
| Module 1 — Data (`web/src/coverage.ts`) | 1–10 | 4 | 5 | 1 |
| Module 2 — Views (`web/src/render.ts, web/src/style.css, web/index.html`) | 11–20 | 4 | 6 | 0 |
| Module 3 — Compare (`compare / compareView`) | 21–30 | 3 | 5 | 2 |
| Module 4 — Inputs (`web/src/main.ts`) | 31–40 | 4 | 4 | 2 |
| Module 5 — DX, CI & docs (`docs/, fixtures/, scripts/, .github/`) | 41–50 | 5 | 5 | 0 |

## Module 1 — Data

Paths: `web/src/coverage.ts` · label `module:data`

### trivial

- **[#1](https://github.com/sorocov-labs/sorocov-web/issues/1) Show which file a parse error came from** (enhancement · good first issue). `addCoverageFile` in `main.ts` throws from `parseMap`, `parseLcov` or `parseEvents` and the status line shows only the message, so with several files picked you can't tell which one was bad.
- **[#2](https://github.com/sorocov-labs/sorocov-web/issues/2) Detect the input format from content, not only the file name** (bug · good first issue). `addCoverageFile` decides by extension: `.sorocov.json` is a map, `.info`/`.lcov` is lcov, anything else is events. A renamed map (`map.json`) is parsed as events and silently ignored.
- **[#6](https://github.com/sorocov-labs/sorocov-web/issues/6) Show dependency files behind a toggle** (enhancement). `lineCoverage` drops soroban-sdk and toolchain lines (`isDependency`). Sometimes you want to see them, for example to check a macro's generated code ran.
- **[#10](https://github.com/sorocov-labs/sorocov-web/issues/10) Accept gzipped inputs** (enhancement). lcov and events files from CI artifacts are often `.gz`.

### medium

- **[#3](https://github.com/sorocov-labs/sorocov-web/issues/3) Branch coverage from lcov `BRDA` records** (enhancement). `parseLcov` reads only `SF` and `DA`. lcov from `cargo llvm-cov --branch` (and sorocov once it records branches) carries `BRDA` lines.
- **[#4](https://github.com/sorocov-labs/sorocov-web/issues/4) Read function records (`FN`/`FNDA`) from lcov** (enhancement). Function coverage is only shown for sorocov maps (`lineCoverage` builds `functions`). lcov input shows no functions.
- **[#5](https://github.com/sorocov-labs/sorocov-web/issues/5) Support several coverage maps for the same module id** (enhancement). `state.maps` can hold two maps with the same `module_id` (for example the same contract loaded twice), and both are rendered from the same hits.
- **[#7](https://github.com/sorocov-labs/sorocov-web/issues/7) Parse Cobertura XML** (enhancement). Projects on GitLab produce Cobertura XML, not lcov.
- **[#9](https://github.com/sorocov-labs/sorocov-web/issues/9) Handle large maps without freezing the tab** (enhancement). `lineCoverage` runs on the main thread. Maps for big contracts with dependency code can have tens of thousands of probes.

### high

- **[#8](https://github.com/sorocov-labs/sorocov-web/issues/8) Per-test coverage when events carry test names** (enhancement). sorocov plans to write the test name into each `events.jsonl` line (sorocov#38). The page merges all events together.

## Module 2 — Views

Paths: `web/src/render.ts, web/src/style.css, web/index.html` · label `module:views`

### trivial

- **[#11](https://github.com/sorocov-labs/sorocov-web/issues/11) Jump between uncovered lines** (enhancement · good first issue). In a long file you have to scroll to find the red lines. `sourceView` already gives each row an `id` of `L<n>`.
- **[#12](https://github.com/sorocov-labs/sorocov-web/issues/12) Link line numbers with `#L<n>` anchors** (enhancement · good first issue). You can't share a link to a line.
- **[#16](https://github.com/sorocov-labs/sorocov-web/issues/16) Show the map's metadata** (enhancement). The section header shows the module id only. The map also has the flush mode, the WASM hash and the probe count.
- **[#19](https://github.com/sorocov-labs/sorocov-web/issues/19) Respect a manual light/dark toggle** (enhancement). The theme follows `prefers-color-scheme` only.

### medium

- **[#13](https://github.com/sorocov-labs/sorocov-web/issues/13) File tree for workspaces with many files** (enhancement). `fileTable` is a flat list. Workspaces with several contracts get long and hard to scan.
- **[#14](https://github.com/sorocov-labs/sorocov-web/issues/14) Sort and filter the file table** (enhancement). The table is sorted by path only.
- **[#15](https://github.com/sorocov-labs/sorocov-web/issues/15) Mark partially covered lines** (enhancement). With branch data (#3), a line where only one side of an `if` ran should look different from a fully covered one.
- **[#17](https://github.com/sorocov-labs/sorocov-web/issues/17) Syntax highlighting for Rust** (enhancement). Source is plain text.
- **[#18](https://github.com/sorocov-labs/sorocov-web/issues/18) Show which tests covered a line** (enhancement). With per-test data (#8), clicking a line should list the tests that reached it.
- **[#20](https://github.com/sorocov-labs/sorocov-web/issues/20) Print-friendly report** (enhancement). Printing the page (or saving as PDF) prints the input boxes and cuts the code table.

## Module 3 — Compare

Paths: `compare / compareView` · label `module:compare`

### trivial

- **[#21](https://github.com/sorocov-labs/sorocov-web/issues/21) Let the user name the two sources** (enhancement · good first issue). The comparison labels sources `WASM` and the lcov file name. `only A` / `only B` is hard to read with two lcov files.
- **[#27](https://github.com/sorocov-labs/sorocov-web/issues/27) Add a native lcov fixture for the example** (documentation). The bundled example has WASM coverage only, so the compare view can't be demonstrated without your own files.
- **[#30](https://github.com/sorocov-labs/sorocov-web/issues/30) Copy the gap list as Markdown** (enhancement). People paste gaps into issues or PR comments.

### medium

- **[#22](https://github.com/sorocov-labs/sorocov-web/issues/22) A gap report: lines only native tests cover** (enhancement). The compare view lists every line of every file. The most useful output is short: "these lines run in native tests but never in the WASM tests".
- **[#23](https://github.com/sorocov-labs/sorocov-web/issues/23) Match files when the two tools use different path styles** (bug). `sameFile` matches on a common suffix of at least two components. Windows backslash paths from one tool and Unix paths from the other are normalised, but a crate path vs a workspace path (`src/lib.rs` vs `counter/src/lib.rs`) only shares two components and can match the wrong file in a workspace with several `src/lib.rs`.
- **[#24](https://github.com/sorocov-labs/sorocov-web/issues/24) Compare more than two sources** (enhancement). Only the first two sources are compared.
- **[#26](https://github.com/sorocov-labs/sorocov-web/issues/26) Diff two runs of the same contract** (enhancement). After adding a test you want to see which lines it newly covered.
- **[#28](https://github.com/sorocov-labs/sorocov-web/issues/28) Explain why a line is native-only** (enhancement). A native-only line is often code that can't run in WASM tests at all (`#[cfg(test)]` helpers, `testutils`-only code), not a missing test.

### high

- **[#25](https://github.com/sorocov-labs/sorocov-web/issues/25) Merge sources into one combined report** (enhancement). Teams want one number: a line is covered if native or WASM tests reach it.
- **[#29](https://github.com/sorocov-labs/sorocov-web/issues/29) Function-level comparison** (enhancement). Line comparison is noisy for macro-heavy code. Contract developers think in entry points.

## Module 4 — Inputs

Paths: `web/src/main.ts` · label `module:inputs`

### trivial

- **[#32](https://github.com/sorocov-labs/sorocov-web/issues/32) Drag and drop files onto the page** (enhancement · good first issue). You have to use the file pickers.
- **[#33](https://github.com/sorocov-labs/sorocov-web/issues/33) Load from a URL with `?lcov=` and `?map=&events=`** (enhancement · good first issue). You can't link someone to a report.
- **[#36](https://github.com/sorocov-labs/sorocov-web/issues/36) Show a list of loaded files with a remove button** (enhancement). There's no way to see what's loaded except Clear.
- **[#40](https://github.com/sorocov-labs/sorocov-web/issues/40) Keep picked source files when coverage is loaded later** (bug). Picking source first and coverage second works, but Load the example clears sources you picked, and Clear clears everything without asking.

### medium

- **[#34](https://github.com/sorocov-labs/sorocov-web/issues/34) Load source files from GitHub at a commit** (enhancement). Picking a source folder is a step people skip, so they only see line numbers.
- **[#35](https://github.com/sorocov-labs/sorocov-web/issues/35) Remember the last session in IndexedDB** (enhancement). Reloading the page loses everything.
- **[#37](https://github.com/sorocov-labs/sorocov-web/issues/37) Read a whole `target/sorocov` folder at once** (enhancement). Users pick the map and events separately, from different folders.
- **[#38](https://github.com/sorocov-labs/sorocov-web/issues/38) Share a report as a single file** (enhancement). Sending someone a report means sending several files.

### high

- **[#31](https://github.com/sorocov-labs/sorocov-web/issues/31) Load coverage from a GitHub Actions artifact** (enhancement). CI produces `lcov.info` and `events.jsonl` as artifacts; downloading and unzipping them by hand is the main friction.
- **[#39](https://github.com/sorocov-labs/sorocov-web/issues/39) Embed mode for other sites** (enhancement). Docs sites and PR bots might want to embed a coverage view.

## Module 5 — DX, CI & docs

Paths: `docs/, fixtures/, scripts/, .github/` · label `module:dx`

### trivial

- **[#41](https://github.com/sorocov-labs/sorocov-web/issues/41) Screenshot and walkthrough in the README** (documentation · good first issue). The README describes the page but shows nothing.
- **[#42](https://github.com/sorocov-labs/sorocov-web/issues/42) Add `og:` meta tags for link previews** (enhancement · good first issue). Links to the Pages site show no preview.
- **[#45](https://github.com/sorocov-labs/sorocov-web/issues/45) Dependabot for npm and GitHub Actions** (enhancement). Nothing proposes dependency updates.
- **[#48](https://github.com/sorocov-labs/sorocov-web/issues/48) Show the app version and the map versions it reads in the footer** (enhancement). When the page and the CLI disagree, users can't tell which version they're on.
- **[#50](https://github.com/sorocov-labs/sorocov-web/issues/50) Troubleshooting page** (documentation). Common problems (no events for a module, a map from a newer sorocov, source not matching) are only explained by status messages.

### medium

- **[#43](https://github.com/sorocov-labs/sorocov-web/issues/43) Browser tests for the views** (enhancement). `npm run smoke` checks the data code only. A broken view only shows up by hand.
- **[#44](https://github.com/sorocov-labs/sorocov-web/issues/44) Keep the example fixture in sync with sorocov** (enhancement). The fixture was generated from sorocov's examples at one commit. If sorocov's map format or example changes, the page can drift silently.
- **[#46](https://github.com/sorocov-labs/sorocov-web/issues/46) Document the input formats** (documentation). The formats the page reads are described in sorocov's CONTRIBUTING.md only briefly.
- **[#47](https://github.com/sorocov-labs/sorocov-web/issues/47) Accessibility pass** (enhancement). The page hasn't been checked with a screen reader or keyboard only. Coverage is shown by colour and ✓/✗ marks.
- **[#49](https://github.com/sorocov-labs/sorocov-web/issues/49) Content Security Policy for the Pages build** (enhancement). The page loads only its own bundle, but nothing enforces that.
