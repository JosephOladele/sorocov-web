#!/usr/bin/env python3
"""Single source for the issue backlog: renders ISSUES.md and the GitHub issues.

    python3 -B scripts/issues.py md   > ISSUES.md
    python3 -B scripts/issues.py json > issues.json   (used to file them)

GitHub number = position in ISSUES + FIRST - 1. Inside issue text, `#@N`
refers to the Nth entry and is rendered as its GitHub number.
"""
import json
import re
import sys

REPO = "https://github.com/sorocov-labs/sorocov-web"
FIRST = 1

MODULES = [
    ("data", "Module 1 — Data", "web/src/coverage.ts"),
    ("views", "Module 2 — Views", "web/src/render.ts, web/src/style.css, web/index.html"),
    ("compare", "Module 3 — Compare", "compare / compareView"),
    ("inputs", "Module 4 — Inputs", "web/src/main.ts"),
    ("dx", "Module 5 — DX, CI & docs", "docs/, fixtures/, scripts/, .github/"),
]

GOOD_FIRST = {1, 2, 11, 12, 21, 32, 33, 41, 42}

# (module, effort, type, title, problem, change, done_when)
ISSUES = [
    # ---------------- data ----------------
    ("data", "trivial", "enhancement", "Show which file a parse error came from",
     "`addCoverageFile` in `main.ts` throws from `parseMap`, `parseLcov` or `parseEvents` and the status line shows only the message, so with several files picked you can't tell which one was bad.",
     "Catch per file and prefix the message with the file name, then keep loading the other files.",
     "Picking a good map and a broken JSON file loads the map and names the broken file in the status line."),
    ("data", "trivial", "bug", "Detect the input format from content, not only the file name",
     "`addCoverageFile` decides by extension: `.sorocov.json` is a map, `.info`/`.lcov` is lcov, anything else is events. A renamed map (`map.json`) is parsed as events and silently ignored.",
     "Sniff the content: an object with a numeric `sorocov` field and `probes` is a map; text starting with `TN:` or `SF:` is lcov; otherwise events. Keep the extension as a hint.",
     "Unit-style checks in `scripts/smoke.mjs` load a map named `x.json` and an lcov named `cov.txt`."),
    ("data", "medium", "enhancement", "Branch coverage from lcov `BRDA` records",
     "`parseLcov` reads only `SF` and `DA`. lcov from `cargo llvm-cov --branch` (and sorocov once it records branches) carries `BRDA` lines.",
     "Parse `BRDA:<line>,<block>,<branch>,<taken>` into a per-line list and expose it on `FileCoverage`. Views can then mark partially covered lines (#@15).",
     "A fixture lcov with `BRDA` lines parses into the expected branches; smoke test covers it."),
    ("data", "medium", "enhancement", "Read function records (`FN`/`FNDA`) from lcov",
     "Function coverage is only shown for sorocov maps (`lineCoverage` builds `functions`). lcov input shows no functions.",
     "Parse `FN` and `FNDA` into `FunctionCoverage` so lcov sections get a function table too.",
     "A fixture with `FN`/`FNDA` shows its functions in the page; smoke test checks the counts."),
    ("data", "medium", "enhancement", "Support several coverage maps for the same module id",
     "`state.maps` can hold two maps with the same `module_id` (for example the same contract loaded twice), and both are rendered from the same hits.",
     "Deduplicate maps by `module_id` and `wasm_sha256`; warn when two maps share a module id but not the hash.",
     "Loading the example map twice renders one section."),
    ("data", "trivial", "enhancement", "Show dependency files behind a toggle",
     "`lineCoverage` drops soroban-sdk and toolchain lines (`isDependency`). Sometimes you want to see them, for example to check a macro's generated code ran.",
     "Add an `allFiles` checkbox that re-renders with `lineCoverage(map, hits, true)`.",
     "Ticking it in the example adds files under `~/.cargo/registry`."),
    ("data", "medium", "enhancement", "Parse Cobertura XML",
     "Projects on GitLab produce Cobertura XML, not lcov.",
     "Add `parseCobertura` using `DOMParser` (no dependency) that returns `FileCoverage[]`, and route `.xml` files to it.",
     "A small Cobertura fixture gives the same lines as its lcov twin in the smoke test."),
    ("data", "high", "enhancement", "Per-test coverage when events carry test names",
     "sorocov plans to write the test name into each `events.jsonl` line (sorocov#38). The page merges all events together.",
     "Keep hits per test as well as merged, and expose `testsForLine(path, line)`. Ignore the field when it is missing.",
     "A fixture with test names answers `testsForLine` correctly in the smoke test. Views add the UI (#@18)."),
    ("data", "medium", "enhancement", "Handle large maps without freezing the tab",
     "`lineCoverage` runs on the main thread. Maps for big contracts with dependency code can have tens of thousands of probes.",
     "Move parsing and `lineCoverage` into a Web Worker (Vite supports `?worker` imports), and show progress in the status line.",
     "A generated 200k-probe map loads without the page becoming unresponsive (describe how you measured)."),
    ("data", "trivial", "enhancement", "Accept gzipped inputs",
     "lcov and events files from CI artifacts are often `.gz`.",
     "Decompress `.gz` files with the browser's `DecompressionStream` before parsing.",
     "A gzipped copy of the example events loads the same coverage."),

    # ---------------- views ----------------
    ("views", "trivial", "enhancement", "Jump between uncovered lines",
     "In a long file you have to scroll to find the red lines. `sourceView` already gives each row an `id` of `L<n>`.",
     "Add Previous / Next uncovered buttons above the source, and `n`/`p` keyboard shortcuts.",
     "In the example, Next goes 33 → 51 → 57."),
    ("views", "trivial", "enhancement", "Link line numbers with `#L<n>` anchors",
     "You can't share a link to a line.",
     "Make line numbers links to `#L<n>` and scroll to the anchor on load.",
     "Opening the page with `#L33` after loading the example scrolls to line 33."),
    ("views", "medium", "enhancement", "File tree for workspaces with many files",
     "`fileTable` is a flat list. Workspaces with several contracts get long and hard to scan.",
     "Group files by directory with collapsible folders and per-folder totals.",
     "A fixture with files in three directories renders three folders with correct totals."),
    ("views", "medium", "enhancement", "Sort and filter the file table",
     "The table is sorted by path only.",
     "Make the headers sortable (path, coverage, uncovered count) and add a filter box.",
     "Sorting by coverage puts the least covered file first."),
    ("views", "medium", "enhancement", "Mark partially covered lines",
     "With branch data (#@3), a line where only one side of an `if` ran should look different from a fully covered one.",
     "Add a third state with its own colour and a tooltip listing taken/not taken branches.",
     "A fixture line with one of two branches taken shows the partial state. Depends on #@3."),
    ("views", "trivial", "enhancement", "Show the map's metadata",
     "The section header shows the module id only. The map also has the flush mode, the WASM hash and the probe count.",
     "Add a small metadata line or `<details>` with `wasm_sha256` (shortened, full on hover), `flush`, probe and word counts.",
     "The example shows `flush: exit` and 823 probes."),
    ("views", "medium", "enhancement", "Syntax highlighting for Rust",
     "Source is plain text.",
     "Add a tiny Rust tokenizer (keywords, strings, comments, numbers) that outputs spans built with `textContent`. No third-party highlighter.",
     "The example source shows highlighted keywords and comments; a malicious `<script>` in a string literal stays text."),
    ("views", "medium", "enhancement", "Show which tests covered a line",
     "With per-test data (#@8), clicking a line should list the tests that reached it.",
     "Clicking a covered line opens a small panel listing test names.",
     "Works on a fixture with test names. Depends on #@8."),
    ("views", "trivial", "enhancement", "Respect a manual light/dark toggle",
     "The theme follows `prefers-color-scheme` only.",
     "Add a toggle that sets `data-theme` on `<html>`, remembered in `localStorage` (wrapped in try/catch), with the CSS variables defined for both.",
     "Switching works and survives a reload."),
    ("views", "medium", "enhancement", "Print-friendly report",
     "Printing the page (or saving as PDF) prints the input boxes and cuts the code table.",
     "Add a print stylesheet that hides inputs, expands all sections and keeps colours.",
     "Print preview of the example shows only the report."),

    # ---------------- compare ----------------
    ("compare", "trivial", "enhancement", "Let the user name the two sources",
     "The comparison labels sources `WASM` and the lcov file name. `only A` / `only B` is hard to read with two lcov files.",
     "Add editable labels next to each loaded source, used in the compare view.",
     "Renaming a source updates the compare headings."),
    ("compare", "medium", "enhancement", "A gap report: lines only native tests cover",
     "The compare view lists every line of every file. The most useful output is short: \"these lines run in native tests but never in the WASM tests\".",
     "Add a summary at the top of the compare section with counts and the line ranges of `only-a` and `only-b` per file, with links into the source.",
     "Comparing the example against a native lcov fixture lists the gap ranges. Add the fixture (#@27)."),
    ("compare", "medium", "bug", "Match files when the two tools use different path styles",
     "`sameFile` matches on a common suffix of at least two components. Windows backslash paths from one tool and Unix paths from the other are normalised, but a crate path vs a workspace path (`src/lib.rs` vs `counter/src/lib.rs`) only shares two components and can match the wrong file in a workspace with several `src/lib.rs`.",
     "Prefer the longest suffix match across all candidates instead of the first match, and show unmatched files in their own list.",
     "A fixture with two `src/lib.rs` files in different crates matches each to the right one."),
    ("compare", "medium", "enhancement", "Compare more than two sources",
     "Only the first two sources are compared.",
     "Let the user pick which two to compare from a dropdown when three or more are loaded.",
     "With three sources loaded, switching the pair updates the view."),
    ("compare", "high", "enhancement", "Merge sources into one combined report",
     "Teams want one number: a line is covered if native or WASM tests reach it.",
     "Add a \"Combined\" section that ORs all loaded sources per line and offers the result as an lcov download.",
     "The combined total for the example plus a native fixture is correct, and the downloaded lcov parses back to the same lines."),
    ("compare", "medium", "enhancement", "Diff two runs of the same contract",
     "After adding a test you want to see which lines it newly covered.",
     "When two sorocov maps share a `wasm_sha256`, or two lcov files share paths, offer a \"before / after\" diff with newly covered and newly uncovered lines.",
     "Loading the example twice with different event files shows the difference."),
    ("compare", "trivial", "documentation", "Add a native lcov fixture for the example",
     "The bundled example has WASM coverage only, so the compare view can't be demonstrated without your own files.",
     "In sorocov's examples, add a native unit test to the counter crate, run `cargo llvm-cov --lcov` on it, make paths relative, and commit the result as `fixtures/example/native.lcov`. Load it with the example.",
     "Load the example shows the compare section; the smoke test checks one known `only-a` line."),
    ("compare", "medium", "enhancement", "Explain why a line is native-only",
     "A native-only line is often code that can't run in WASM tests at all (`#[cfg(test)]` helpers, `testutils`-only code), not a missing test.",
     "Flag lines inside `#[cfg(test)]` or `#[cfg(feature = \"testutils\")]` blocks when the source is loaded (a simple brace-matching scan), and dim them in the gap report.",
     "A fixture with a `#[cfg(test)]` module is dimmed."),
    ("compare", "high", "enhancement", "Function-level comparison",
     "Line comparison is noisy for macro-heavy code. Contract developers think in entry points.",
     "When both sources have function data, show functions covered by only one source.",
     "Works on fixtures with `FN` records. Depends on #@4."),
    ("compare", "trivial", "enhancement", "Copy the gap list as Markdown",
     "People paste gaps into issues or PR comments.",
     "Add a \"Copy as Markdown\" button that copies the gap report as a list.",
     "Clicking it puts a Markdown list on the clipboard."),

    # ---------------- inputs ----------------
    ("inputs", "high", "enhancement", "Load coverage from a GitHub Actions artifact",
     "CI produces `lcov.info` and `events.jsonl` as artifacts; downloading and unzipping them by hand is the main friction.",
     "Accept a GitHub run URL plus a token typed by the user (kept in memory only), list the run's artifacts with the REST API, download the zip, and unzip it in the browser with `DecompressionStream` (deflate-raw) and a minimal zip reader.",
     "A public test repository's artifact loads. The token never leaves `api.github.com` requests."),
    ("inputs", "trivial", "enhancement", "Drag and drop files onto the page",
     "You have to use the file pickers.",
     "Accept files dropped anywhere on the page and route them like `coverage-input` (and folders like `source-input` where the browser allows it).",
     "Dropping the example files loads the example."),
    ("inputs", "trivial", "enhancement", "Load from a URL with `?lcov=` and `?map=&events=`",
     "You can't link someone to a report.",
     "Read `lcov`, `map`, `events` and `source` query parameters, fetch those URLs (CORS permitting), and load them. Show a clear error when a fetch fails.",
     "Hosting the example files and opening the page with the parameters loads them."),
    ("inputs", "medium", "enhancement", "Load source files from GitHub at a commit",
     "Picking a source folder is a step people skip, so they only see line numbers.",
     "Add a `owner/repo@ref` field. For each file in the report, fetch it from `raw.githubusercontent.com` at that ref, matching by path.",
     "For a public repository the example-style paths resolve and the source shows."),
    ("inputs", "medium", "enhancement", "Remember the last session in IndexedDB",
     "Reloading the page loses everything.",
     "Save loaded files to IndexedDB (wrapped in try/catch, it may be unavailable) and offer to restore them on load.",
     "Reload restores the previous report; private windows still work."),
    ("inputs", "trivial", "enhancement", "Show a list of loaded files with a remove button",
     "There's no way to see what's loaded except Clear.",
     "List loaded maps, event files, lcov files and source count, each removable.",
     "Removing the events file re-renders with zero events."),
    ("inputs", "medium", "enhancement", "Read a whole `target/sorocov` folder at once",
     "Users pick the map and events separately, from different folders.",
     "Add a folder picker that finds `*.sorocov.json` under `target/` and `target/sorocov/events.jsonl`, and `test_snapshots` directories, in one go.",
     "Picking the example workspace folder loads everything."),
    ("inputs", "medium", "enhancement", "Share a report as a single file",
     "Sending someone a report means sending several files.",
     "Add \"Download report\" that writes one JSON bundle (map, merged hits, sources if loaded) the page can load back.",
     "The bundle loads back to the same view."),
    ("inputs", "high", "enhancement", "Embed mode for other sites",
     "Docs sites and PR bots might want to embed a coverage view.",
     "Support `?embed=1` that hides inputs and chrome, and document an `<iframe>` snippet with the URL parameters from #@33.",
     "An embed example page in `docs/` works locally."),
    ("inputs", "trivial", "bug", "Keep picked source files when coverage is loaded later",
     "Picking source first and coverage second works, but Load the example clears sources you picked, and Clear clears everything without asking.",
     "Make Load the example ask before replacing user files, and keep sources when only coverage is replaced.",
     "Sources picked before loading new coverage stay."),

    # ---------------- dx ----------------
    ("dx", "trivial", "documentation", "Screenshot and walkthrough in the README",
     "The README describes the page but shows nothing.",
     "Add a light and dark screenshot of the example and a short walkthrough of the three inputs.",
     "README shows the screenshots (SVG or optimised PNG; the malware guard rejects binaries, so use SVG or add an allowed path with a maintainer)."),
    ("dx", "trivial", "enhancement", "Add `og:` meta tags for link previews",
     "Links to the Pages site show no preview.",
     "Add `og:title`, `og:description` and an SVG `og:image` in `web/index.html`, assuming the URL `sorocov-labs.github.io/sorocov-web`.",
     "The tags are present in the built `dist/index.html`."),
    ("dx", "medium", "enhancement", "Browser tests for the views",
     "`npm run smoke` checks the data code only. A broken view only shows up by hand.",
     "Add a Playwright (or plain Chrome DevTools Protocol) test that builds the site, loads the example and checks the summary text and the number of red rows. Run it in CI.",
     "CI fails when the view stops rendering the example."),
    ("dx", "medium", "enhancement", "Keep the example fixture in sync with sorocov",
     "The fixture was generated from sorocov's examples at one commit. If sorocov's map format or example changes, the page can drift silently.",
     "Add a weekly workflow that checks out sorocov at main, regenerates the fixture with its CLI, and opens an issue if the result differs.",
     "The workflow passes actionlint and runs on `workflow_dispatch`."),
    ("dx", "trivial", "enhancement", "Dependabot for npm and GitHub Actions",
     "Nothing proposes dependency updates.",
     "Add `.github/dependabot.yml` for npm and github-actions, weekly, grouped.",
     "The file passes GitHub's schema check."),
    ("dx", "medium", "documentation", "Document the input formats",
     "The formats the page reads are described in sorocov's CONTRIBUTING.md only briefly.",
     "Write `docs/formats.md` with the coverage map fields, the `events.jsonl` line format, the snapshot event shape the page reads, and which lcov records are used.",
     "The page exists and is linked from the README."),
    ("dx", "medium", "enhancement", "Accessibility pass",
     "The page hasn't been checked with a screen reader or keyboard only. Coverage is shown by colour and ✓/✗ marks.",
     "Check with axe or Lighthouse, add labels and `aria` attributes where missing, and make sure covered/uncovered is announced (not colour alone).",
     "Lighthouse accessibility score of 95+ on the example; the PR lists what changed."),
    ("dx", "trivial", "enhancement", "Show the app version and the map versions it reads in the footer",
     "When the page and the CLI disagree, users can't tell which version they're on.",
     "Show `package.json`'s version and `MAP_VERSIONS` in the footer (Vite can inject the version with `define`).",
     "The footer shows `v0.1.0 · maps v1`."),
    ("dx", "medium", "enhancement", "Content Security Policy for the Pages build",
     "The page loads only its own bundle, but nothing enforces that.",
     "Add a strict CSP `<meta>` to `web/index.html` (`default-src 'self'`, no inline scripts) and make sure the URL inputs (#@33) still work with `connect-src` set appropriately.",
     "The built site works with the CSP and the browser console shows no violations."),
    ("dx", "trivial", "documentation", "Troubleshooting page",
     "Common problems (no events for a module, a map from a newer sorocov, source not matching) are only explained by status messages.",
     "Write `docs/troubleshooting.md` with each status message the page shows and what to do.",
     "Each message in `main.ts` has an entry."),
]

def num(i):  # 1-based index -> GitHub number
    return FIRST + i - 1


def expand(text):
    return re.sub(r"#@(\d+)", lambda m: f"#{num(int(m.group(1)))}", text)


def body(i, issue):
    mod, effort, typ, title, problem, change, done = issue
    return (f"## Problem\n\n{expand(problem)}\n\n## What to do\n\n{expand(change)}\n\n"
            f"## Acceptance criteria\n\n- [ ] {expand(done)}\n- [ ] `npm run build` and `npm run smoke` pass\n"
            f"- [ ] Docs and `CHANGELOG.md` updated if behaviour changed\n\n"
            f"Module: `module:{mod}` · Effort: `{effort}`. Comment to claim this issue and wait to be assigned; see [CONTRIBUTING.md]({REPO}/blob/main/CONTRIBUTING.md).\n")


def labels(i, issue):
    mod, effort, typ = issue[:3]
    out = [typ, f"module:{mod}", effort, "Stellar Wave"]
    if i in GOOD_FIRST:
        out.append("good first issue")
    return out


def md():
    o = ["# Issues", "",
         f"{len(ISSUES)} scoped issues, grouped by module and tagged **trivial** / **medium** / **high** by implementation effort, not importance.", "",
         "Every issue says what is true today (naming real files and functions in this repository), what to change, and how a reviewer knows it is done.", "",
         f"**All of them are filed as [GitHub issues]({REPO}/issues) with the same numbers.** This file is the readable index; claiming, assignment and discussion happen on GitHub. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.", "",
         "## Where to start", "",
         "New here? These are small and have an obvious finished state: " + ", ".join(f"[#{num(i)}]({REPO}/issues/{num(i)})" for i in sorted(GOOD_FIRST)) + ".", "",
         f"Biggest impact: **#{num(31)}** (load coverage straight from a GitHub Actions artifact), **#{num(22)}** (native vs WASM gap report) and **#{num(32)}** (drag and drop).", "",
         "| Module | Issues | trivial | medium | high |", "|---|---|---|---|---|"]
    for key, name, paths in MODULES:
        idx = [i for i, x in enumerate(ISSUES, 1) if x[0] == key]
        c = lambda e: sum(1 for i in idx if ISSUES[i-1][1] == e)
        o.append(f"| {name} (`{paths}`) | {num(idx[0])}–{num(idx[-1])} | {c('trivial')} | {c('medium')} | {c('high')} |")
    for key, name, paths in MODULES:
        o += ["", f"## {name}", "", f"Paths: `{paths}` · label `module:{key}`"]
        for effort in ("trivial", "medium", "high"):
            items = [(i, x) for i, x in enumerate(ISSUES, 1) if x[0] == key and x[1] == effort]
            if not items:
                continue
            o += ["", f"### {effort}", ""]
            for i, x in items:
                gfi = " · good first issue" if i in GOOD_FIRST else ""
                o.append(f"- **[#{num(i)}]({REPO}/issues/{num(i)}) {x[3]}** ({x[2]}{gfi}). {expand(x[4])}")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["md"]:
        sys.stdout.write(md())
    elif sys.argv[1:] == ["json"]:
        json.dump([{"number": num(i), "title": x[3], "body": body(i, x), "labels": labels(i, x)}
                   for i, x in enumerate(ISSUES, 1)], sys.stdout, indent=1)
    else:
        sys.exit(__doc__)
