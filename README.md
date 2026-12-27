# Photo Story Planner

A client puts the photos of a life story in order. An AI step then suggests one movement between every two photos, before any money is spent on making the video.

This is an exercise for an AI implementation course. It is a small version, with made-up data, of a real product.

## What is left out, and why

In the full product, old photos are repaired before the planning, and the video clips are made after it:

send the album > repair the photos > **plan the movements** > make the clips

This version has only the first step and the planning. Repairing needs real photos of people, which do not belong in a public repo, and every try costs money. One AI step is enough to show how to design, place, manage and test a product.

## The four stages

| Stage | Where to look | Status |
| --- | --- | --- |
| 1. Design | [spec.md](spec.md), [architecture.md](architecture.md) | Done |
| 2. Place | [architecture.md, section 5](architecture.md#5-place-where-each-part-runs), [.env.example](.env.example) | Done |
| 3. Manage | [practice.md](practice.md), [CLAUDE.md](CLAUDE.md), the [tickets](https://github.com/missalona/photo-story-planner/issues) and the [board](https://github.com/users/missalona/projects/1) | Done |
| 4. Test and eval | [tests/](tests), [evals/](evals) and the [automatic check](.github/workflows/tests.yml) on every pull request | Done |

Deployment is the next lesson and is not a part of this exercise. The website itself (milestone `v3 website`) is planned but not built.

## Run the tests

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m pytest
```

On a Mac, write `.venv/bin/python` instead of `.venv/Scripts/python`. The tests are free and need no key.

## Run the evals

A test has one right answer. An eval asks if the answer of the AI model is good, and gives a score. The ten cases are in [evals/cases.yaml](evals/cases.yaml).

```
.venv/Scripts/python -m evals.run
.venv/Scripts/python -m evals.run --yes
```

The first command only says the highest price, about 1 cent. The second one asks the real model, so it needs a key in `.env`, and adds the score to [evals/history.csv](evals/history.csv).

The first score, on 2026-12-27, is 10 of 10, and the run cost $0.0013. This is one run of ten small cases, so it is a starting point and not a proof. A new case is added whenever a real answer turns out to be bad.
