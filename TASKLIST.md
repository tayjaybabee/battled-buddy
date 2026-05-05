# BattLED Buddy Task List

This is the working task list for turning the current prototype into a fully packaged and documented app.

## Project Foundation

- [ ] Confirm the final product name and supported hardware names.
- [ ] Define the target audience and release scope.
- [ ] Reorganize the repo into clearer folders such as `arduino/`, `python/`, `docs/`, and `assets/`.
- [ ] Add a proper license after deciding the intended reuse terms.
- [ ] Add screenshots, GIFs, or photos for the project overview.

## Python App Packaging

- [ ] Convert `battery_sender.py` into an installable Python package.
- [ ] Add `pyproject.toml` with package metadata and dependency declarations.
- [ ] Add a console entry point such as `battled-buddy`.
- [ ] Add a package version and `--version` CLI flag.
- [ ] Add config support for interval, baud rate, port selection, and send-only-on-change behavior.
- [ ] Add a serial-port discovery command.
- [ ] Add clearer runtime errors and troubleshooting output.
- [ ] Add a one-shot or test-send mode for setup validation.

## Arduino Packaging

- [ ] Clean up the sketch naming and folder layout so it matches the project identity.
- [ ] Document the exact supported board model and required board package.
- [ ] Document required libraries and Arduino IDE setup steps.
- [ ] Group configurable display constants near the top of the sketch.
- [ ] Add optional serial debug output for troubleshooting.
- [ ] Document how malformed or missing serial input is handled.

## Documentation

- [ ] Expand `README.md` into a polished project homepage.
- [ ] Add a full installation guide for Python and Arduino setup.
- [ ] Add a hardware/setup guide.
- [ ] Add a CLI usage guide with examples.
- [ ] Add a protocol reference for the serial message format.
- [ ] Add a troubleshooting guide.
- [ ] Add a developer guide for local development and releases.
- [ ] Add a changelog.

## Quality and Testing

- [ ] Add unit tests for payload formatting, config parsing, and send-only-on-change behavior.
- [ ] Add tests for port detection with mocked serial devices.
- [ ] Add tests for missing-battery handling.
- [ ] Add linting and formatting tools.
- [ ] Add CI to run tests and checks on push and pull requests.
- [ ] Add a hardware smoke-test checklist for releases.

## Distribution

- [ ] Decide whether releases will ship via `pip`, `pipx`, standalone executables, or a mix.
- [ ] If targeting non-technical users, build a Windows executable.
- [ ] Publish release artifacts for the Python side.
- [ ] Provide a clean downloadable Arduino sketch bundle.
- [ ] Define versioning and release-note conventions.
- [ ] Decide whether to publish to PyPI.

## Nice-to-Have Polish

- [ ] Add project branding assets such as an icon and social preview image.
- [ ] Consider background or tray behavior for the host app.
- [ ] Consider auto-connect and optional auto-start behavior.
- [ ] Consider support-friendly log export or diagnostics capture.

## Suggested First Milestone

- [ ] Add `pyproject.toml` and package the Python sender.
- [ ] Add a proper CLI entry point and version flag.
- [ ] Add installation and flashing docs.
- [ ] Add a small automated test suite and CI.
- [ ] Cut an initial `v0.1.0` release once setup is reproducible on a fresh machine.
