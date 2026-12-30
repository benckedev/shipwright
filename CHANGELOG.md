# Changelog

Based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), with [semantic versioning](https://semver.org/).

## [4.0.0] - 2026-12-30

### Changed

- English is now the default language of the skill, scripts, examples and documentation. The agent is still told to answer in the user's language.
- The skill no longer targets specific agents. The 11 specialized roles are plain Markdown instructions in `skills/shipwright/roles/`.
- Reports use ISO dates and decimal points by default. Set `date_format` and `decimal_comma` for other conventions.

### Added

- The memory filter also rejects US Social Security numbers.

### Removed

- `install.py` and its launchers. Install with `npx skills add benckedev/shipwright --skill "*" -g`.

### Upgrading

If you used `install.py`, run it with `--uninstall` from your 3.x copy before installing 4.0.0. Local memory is kept and remains compatible.

## [3.2.0] - 2026-12-30

- Installation with `npx skills add`, including the 20 shortcuts.

## [3.1.1] - 2026-12-30

- First public version.

[4.0.0]: https://github.com/benckedev/shipwright/releases/tag/v4.0.0
[3.2.0]: https://github.com/benckedev/shipwright/releases/tag/v3.2.0
[3.1.1]: https://github.com/benckedev/shipwright/releases/tag/v3.1.1
