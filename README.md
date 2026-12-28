# Cue / Eight — Python Billiards

A desktop, two-player 8-ball-inspired pool game built in Python and Pygame. It extends our original university object-oriented programming project with an original dark-club interface, English source code, a predictive first-contact guide, and a reproducible gameplay demonstration.

![Actual game screenshot](assets/screenshot.png)

## Features

- Two local players, 16 numbered balls, six pockets, open-table group assignment and scoring.
- Fixed-step simulation (240 Hz), rolling friction, equal-mass elastic collisions, rail reflection and pocket detection.
- Mouse aiming with an approximate first-contact / cushion guide; adjustable shot power, cue visual and shot feedback.
- Resizable desktop window with a score panel, pocketed ball tray, active turn and winner display.
- Fouls, cue-ball respot, legal replay and eight-ball win/loss conditions.
- Command-line mode, automated tests and a reproducible, captioned demo.

This is a **simplified educational 8-ball variant**, not a claim of full official tournament rules or a physically exact simulation.

## Quick start

Requires Python 3.11 or newer (desktop window support) and Pygame.

```bash
python -m venv .venv
# Windows Git Bash:
source .venv/Scripts/activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Optional names: `python main.py Alex Jordan`. Windows users can also double-click `run_game.bat` after installing Python.

| Control | Action |
| --- | --- |
| Pointer over table | Aim |
| Mouse wheel / Up / Down | Adjust power |
| Click or drag on power bar | Adjust power precisely |
| Left click on table / Space / Shoot | Take shot |
| R | Reset the match when balls are still |
| Escape | Quit |

The game prevents new shots and changes to power while the balls are rolling. To play without graphics: `python main.py --console`.

## Architecture

```mermaid
classDiagram
    Ball <|-- CueBall
    Ball <|-- SolidBall
    Ball <|-- StripeBall
    Ball <|-- EightBall
    Ball --> Vector
    Table *-- Ball
    Table *-- Pocket
    Collision <|-- RailCollision
    Collision <|-- BallCollision
    PhysicsEngine *-- RailCollision
    PhysicsEngine *-- BallCollision
    Match --> Player : two players
    Match --> Table
    Match --> Cue
    Match --> PhysicsEngine
    Match --> Rule : ordered rules
    Rule <|-- FoulRule
    Rule <|-- WinRule
    Rule <|-- AssignmentRule
    Rule <|-- ReplayRule
    GameSession --> Match
    Renderer --> GameSession
    PhysicsEngine ..> Shot : records
    Match ..> ShotResult : produces
```

The renderer never decides the outcome of a shot. `GameSession` bridges the UI and the same match/physics/rules code used by the console and demo. See [architecture notes](docs/architecture.md).

## Test

```bash
python -m unittest discover -v
```

The checked release passed **60 tests**: the 55 original regression tests (translated to English) plus five controller tests. The full verified output is in [test-results.txt](docs/test-results.txt). The integration suite runs seeded random matches, so it can take a minute. GitHub Actions runs the suite on push and pull request.

## Demo video

The [demo video](docs/Cue_Eight_Demo.mp4) is included in this repository. The video is a roughly five-minute English-captioned walkthrough rendered directly from the updated game, with explicitly labelled staged practice positions. It has no audio track.

To reproduce it, install FFmpeg on your PATH, install requirements, and run:

```bash
python tools/make_demo.py
```

The demo is a small standalone MP4. Download it to watch locally.

## Contributors

- [Mohamed AAZOUNI](https://github.com/mohamedaazouni10-code)
- [Khalid AZIZ](https://github.com/Khalidaziz999)
- [Yassine AIT-ELHASSAN](https://github.com/yassine68595)

Originally developed as a group object-oriented programming assignment. The portfolio edition builds on the team's original work. See [CONTRIBUTING.md](CONTRIBUTING.md) for collaboration and [LICENSE_NOTICE.md](LICENSE_NOTICE.md) before public release.

## Limitations / future roadmap

- Local two-player only; no online matchmaking, AI opponent or tournament mode.
- Aiming guide estimates only first contact or first cushion, not subsequent paths or spin.
- The physics intentionally uses a simplified constant-friction model and equal-mass elastic contacts.
- GPU acceleration and accessibility options can be improved in future releases.
