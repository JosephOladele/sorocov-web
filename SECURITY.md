# Security policy

## Reporting a vulnerability

Please report security problems privately through [GitHub private vulnerability reporting](https://github.com/sorocov-labs/sorocov-web/security/advisories/new), not in a public issue.

sorocov-web is a static page. It reads files the user picks, in the browser, and sends nothing anywhere. A file that makes the page run script (for example HTML from a path or source line ending up in the DOM), send data off the page, or hang the tab is a vulnerability: please report it.

**Wrong coverage** in the viewer (it disagrees with `sorocov report` for the same files) is a bug. Report it with the files.

## Supply-chain safety for contributors

Open-source Stellar repositories have been targeted by malicious pull requests that hide code in editor tasks or build scripts. This repository defends against that from day one:

- **Every PR runs the malware guard** (`.github/workflows/malware-guard.yml`, which reads files and executes nothing). It fails a PR that adds `.vscode/tasks.json` or auto-run editor settings, npm install scripts, files named like fonts or images that contain text, symlinks pointing out of the repository, binaries, or code hidden behind long runs of whitespace.
- **Keep PRs to the files the issue needs.** A PR that touches unrelated files, especially editor config, build scripts or dependency sources, will be closed.
- **New dependencies come from the npm registry** and need discussion in the issue first. Install with `npm ci --ignore-scripts`.
- **Protect yourself.** Don't open a repository in VS Code or Cursor with automatic tasks allowed until you trust it (`"task.allowAutomaticTasks": "off"`). Read `package.json` scripts before you run them on code you did not write.

`npm audit` runs weekly and on every dependency change (`.github/workflows/security.yml`).
