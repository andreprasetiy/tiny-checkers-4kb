# Checkers engine in 4 KB of Python

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/andreprasetiy/tiny-checkers-4kb/rank.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/andreprasetiy/tiny-checkers-4kb/reward.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)

`main.py` is the whole engine for 8x8 English draughts, written for the make.fun
competition "The strongest checkers engine in 4 KB of Python".

## How it plays

- Negamax alpha-beta search with a material and advancement evaluation.
- Captures are forced and searched past the horizon (quiescence), so the
  engine does not stop in the middle of an exchange.
- The search stops at a fixed node budget, never at a clock, so the same
  position always gets the same move on a replay.
- Standard library only (Python 3.13). It reads nothing but the env at
  `MAKEFUN_ENV_URL`, which it talks to over HTTP.

## Run it

    MAKEFUN_ENV_URL=http://localhost:8080 python main.py

It plays every game the env serves, one after another, and exits when the
env answers `done`.

## Licence

MIT, see [LICENSE](LICENSE).
