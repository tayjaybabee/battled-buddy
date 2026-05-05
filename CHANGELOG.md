# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Poetry packaging metadata, a versioned CLI entry point, and an installable `battled_buddy` package.
- CLI support for `--version`, `--list-ports`, and `--send-once`.
- Automated tests for payload formatting, battery reading, port detection, CLI config, and version metadata.
- Contributor workflow docs in `CONTRIBUTING.md`, `AGENTS.md`, `.github/copilot-instructions.md`, and `.github/pull_request_template.md`.
- GitHub Actions workflows for CI, release publishing, and Release Please automation.
- MIT licensing and initial developer/setup documentation.

### Changed
- Promoted the original one-file sender into a reusable package while keeping `battery_sender.py` as a compatibility wrapper.
- Refreshed project docs around the temporary `BattLED Buddy` identity.

### Fixed
- Repository structure now supports repeatable installs, test runs, and release automation instead of ad hoc local execution.
