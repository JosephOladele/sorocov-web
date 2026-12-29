# Changelog

All notable changes to sorocov-web are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Viewer for sorocov coverage maps (version 1) with `events.jsonl` or Soroban test snapshots, and for lcov files: per-file totals and uncovered ranges, annotated source from a picked folder, and per-function block counts.
- Native vs WASM comparison: with two sources loaded, lists the lines only one of them covers.
- Built-in example from sorocov's counter contract, and a smoke test that checks the page's numbers against `sorocov report`.
