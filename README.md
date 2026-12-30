<p align="center">
  <img src="store_assets/banners/github_banner_1280x480.png" alt="Tetromino Tetris Banner" width="100%"/>
</p>

<h1 align="center">Tetromino Tetris</h1>
<p align="center"><b>Stack. Clear. Beat the Record.</b></p>

<p align="center">
  <a href="https://shivamkr12.itch.io/tetromino-tetris"><img src="https://img.shields.io/badge/Download_on-itch.io-FA5C5C?style=for-the-badge&logo=itchdotio&logoColor=white" alt="itch.io"/></a>
  <a href="https://shivamkr12.itch.io/"><img src="https://img.shields.io/badge/More_Games-shivamkr12.itch.io-222222?style=for-the-badge&logo=itchdotio&logoColor=FA5C5C" alt="More Games"/></a>
  <a href="https://github.com/ShivamKR12/Tetris-Android/releases"><img src="https://img.shields.io/github/v/release/ShivamKR12/Tetris-Android?style=for-the-badge&label=APK" alt="Latest Release"/></a>
  <img src="https://img.shields.io/badge/Built_with-pygame--ce_2.5.7-4B8BBE?style=for-the-badge&logo=python&logoColor=white" alt="pygame-ce"/>
</p>

**Available Platforms:** Android & Desktop (Windows)

> **Unsigned Desktop Build Notice:** Desktop builds are unsigned — Windows may show a SmartScreen warning. Choose **More info → Run anyway**, or inspect the source code on GitHub.

## Gameplay Preview

<p align="center">
  <img src="store_assets/gifs/gameplay.gif" alt="Tetromino Tetris Gameplay GIF" width="260"/>
</p>

## Screenshots

<table><tr><td align="center"><img src="store_assets/screenshots/01_menu.png" width="220" alt="Menu"/><br/><sub>Menu</sub></td><td align="center"><img src="store_assets/screenshots/02_settings.png" width="220" alt="Settings"/><br/><sub>Settings</sub></td><td align="center"><img src="store_assets/screenshots/03_gameplay_1.png" width="220" alt="Gameplay 1"/><br/><sub>Gameplay 1</sub></td><td align="center"><img src="store_assets/screenshots/04_gameplay_2.png" width="220" alt="Gameplay 2"/><br/><sub>Gameplay 2</sub></td></tr></table>

## Features

- Classic falling-block gameplay with **top-right `PAUSE`**, next-piece preview box, and classic rainbow **game-over wave animation**
- 3D neon space-arcade beveled buttons with cyan/amber glow rim, press-sink feel, and cached shade overlays (`v2.1.0`)
- Full audio pack (`v2.1.0`): upbeat arcade `bgm.ogg`, `click.ogg`, `drop.ogg`, `clear.wav`, and `gameover.ogg` with `SOUND` toggle
- Persistent high score (`record`) and speed selection (`SLOW` / `NORMAL` / `FAST`)

## Controls

Swipe left/right to move, swipe down to soft-drop, tap to rotate. Tap **PAUSE** (top-right) or press **Back** to pause.

## Build from Source

Built automatically via GitHub Actions with **Buildozer + custom `pygame-ce 2.5.7` recipe + 2-tier caching** (~2–3 min per cached push).

```bash
pip install buildozer
buildozer -v android debug
```

## Version Control & Contributing

- [`VERSIONING.md`](VERSIONING.md) — complete SemVer, branching, commit, secret hygiene, and release rules
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — pull request & local verification workflow
- [`CHANGELOG.md`](CHANGELOG.md) — release history (`v2.1.0`, `v2.0.0`, `v1.0.0`)

## More Games & Source

- Play all games: [shivamkr12.itch.io](https://shivamkr12.itch.io/)
- This game on itch.io: [https://shivamkr12.itch.io/tetromino-tetris](https://shivamkr12.itch.io/tetromino-tetris)
- GitHub repository: [https://github.com/ShivamKR12/Tetris-Android](https://github.com/ShivamKR12/Tetris-Android)
