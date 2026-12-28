# Architecture and rules

## Modules

| Module | Responsibility |
|---|---|
| vector.py, balls.py, table.py | Value operations, abstract ball hierarchy, table and pockets |
| collisions.py, engine.py, cue.py, shot.py | Collision detection/resolution, fixed-step simulation, strike, shot data |
| player.py, rules.py, match.py | Encapsulated player, ordered rule objects, score and turn |
| session.py | Time accumulator, input guards, game states, aim estimation and session history |
| interface.py | Pygame event handling, scaled viewport and original rendered art |
| main.py | Desktop entry point and console mode |
| test_*.py, fakes.py | Unit/integration tests and test doubles |
| tools/ | Reproducible demo recording and isolated practice layouts |

## Flow

```mermaid
sequenceDiagram
    actor Player
    participant UI as Renderer / GameSession
    participant Match
    participant Engine as PhysicsEngine
    participant Rules
    Player->>UI: Aim, power, shoot
    UI->>Match: launch(angle, power)
    loop Fixed time steps until stopped
        UI->>Engine: step(table, dt, shot)
    end
    UI->>Match: conclude(shot)
    Match->>Rules: apply(shot, match, result)
    Match-->>UI: ShotResult
    UI-->>Player: Scores and turn
```

## Simplified rule variant

1. No contact, wrong first ball or pocketing the cue ball is a foul.
2. Pocketing the eight ball is legal only if the assigned group was cleared before this shot and no foul occurred. Otherwise the opponent wins.
3. The first legally pocketed colour ball after the break assigns both groups.
4. Pocketing an eligible ball without a foul lets the shooter continue.
5. A point is recorded for each pocketed ball of the shooter's assigned group. As in the original model, scores are shot credits rather than a count of every ball of each type ever pocketed.
6. After a scratch during an unfinished match, the cue ball respots at the nearest available position.

These rules intentionally match the project's educational variant rather than an official league rulebook.

## Release changes

- Original French identifiers converted to English names consistently across source and tests.
- Original valid-shot semantics retained and covered by the translated regression suite.
- Replaced graphics, improved visual feedback and responsive window scaling.
- Added finite-number input checks and a fixed-timestep controller independent of rendering speed.
- Added predictive aiming and controller unit tests.
- Added English documentation, requirements, collaboration guide and CI configuration.
- Demo recording uses the exact live Renderer and GameSession, including deliberately arranged practice scenarios.
