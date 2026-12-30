# Changelog — `Tetris-Android`

All notable changes to this project are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versioning follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Complete version control & release governance (`.gitignore`, `.gitattributes`, `VERSIONING.md`, `CONTRIBUTING.md`, `CHANGELOG.md`).

## [2.2.0] - 2026-12-30

### Added & Fixed
- Added pre-baked seamless dimmed space-nebula full-screen backdrop with cyan border frame around the centered `750x940` playfield (zero black bars).
- Updated menu, pause, game-over, and gameplay `process_input()` coordinate transforms for the offset centered viewport.

## [2.1.0] - 2026-12-30

### Changed & Added
- Added 5-file arcade audio pack (`bgm.ogg`, `click.ogg`, `drop.ogg`, `clear.wav`, `gameover.ogg`) & `SOUND` toggle
- Upgraded neon 3D tactile buttons with glossy top rim & cached shade overlays

### Fixed (CI)
- Replaced missing `curl`/`unzip` with Python stdlib `urllib.request` + `zipfile` in `.github/workflows/build.yml` for reliable automated itch.io deploys inside `kivy/buildozer:latest`.

## [2.0.0] - 2026-12-29

### Added
- Fixed swallowed `PAUSE` tap & moved button to top-right
- Added classic rainbow `GAMEOVER_ANIM` & bespoke pixel-art social badges

## [1.0.0]

- Initial Android port packaged with Buildozer + `pygame-ce`.
