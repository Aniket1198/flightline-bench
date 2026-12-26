# Flightline Bench

[![Verify work samples](https://github.com/Aniket1198/flightline-bench/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/Aniket1198/flightline-bench/actions/workflows/check.yml)

Five reproducible coding tasks built around flight telemetry, scientific computing and maintenance. Each project pairs an implementable specification with a starter, a working solution, a second way to check the result, and deliberately faulty variants.

**Start with [continuous separation](tasks/conflict/instruction.md).** Two tracks can touch the boundary at a single instant between samples. The [C++ solution](tasks/conflict/solution/main.cpp) prunes pairs using swept boxes and then intersects the horizontal and vertical time intervals. The [judge](tasks/conflict/checks.py) checks the answer without relying on that index.

## Run a review

On Linux with Python 3.11+, Node 24, GNU Make and g++ with C++20 support, run these commands in the repository root. No package downloads are needed for local grading.

    make check
    make replay
    make export

To review one solution, run the following command. Substitute the path to your own trusted source directory to test another implementation.

    python3 -m bench.run relay --candidate tasks/relay/solution --seed 314159

## Projects and local evidence

| Project | Exercise | Reference | Starter | Mutants caught |
| --- | --- | ---: | ---: | ---: |
| [Relay](tasks/relay/instruction.md) | Build a TypeScript event-time recorder with revisions and tombstones | 1.00 | 0.00 | 3/3 |
| [Plume](tasks/plume/instruction.md) | Port a Python finite-volume transport model to C++20 | 1.00 | 0.00 | 3/3 |
| [Conflict](tasks/conflict/instruction.md) | Accelerate a continuous-time pair search over 60,000 tracks | 1.00 | 0.00 | 3/3 |
| [Rotor](tasks/rotor/instruction.md) | Train and quantise an int8 vibration classifier in Python | 1.00 | 0.00 | 3/3 |
| [Ledger](tasks/ledger/instruction.md) | Repair a multi-module Python and SQLite reservation service | 1.00 | 0.00 | 4/4 |

Results cover 25 case groups per seed. Read the raw reports for [314159](reports/gates.json) and [1729](reports/replay.json). The tests include an eight-writer database race, transport conservation, frame invariance, invalid-output rejection and independent reproduction of exported rewards.

## Where the runtime went

Measured on one x86-64 Linux host with g++ 14.2. The [timing script](tools/profile.py) alternates execution order and verifies every result. Each cell is the median of five process runs after warm-up, including input and output. Compilation is excluded.

| Sparse tracks | All pairs | Swept boxes | Ratio |
| ---: | ---: | ---: | ---: |
| 1,000 | 18.813 ms | 3.268 ms | 5.76× |
| 4,000 | 285.764 ms | 10.758 ms | 26.56× |
| 10,000 | 1,631.384 ms | 18.355 ms | 88.88× |

These [measurements](reports/profile.json) are specific to widely separated tracks. When many projected intervals overlap, the active set may grow to the entire input and the sweep can take quadratic time.

## Review material

* [Discovery log](docs/discovery.md) explains the upstream ideas, scope decisions and a grading issue identified during development.
* [Verification guide](docs/verification.md) explains scores, packaging, trust boundaries and trial review.
* [Trial summary](reports/trials.json) deliberately leaves difficulty unresolved. There have been no agent rollouts.
* [Workflow](.github/workflows/check.yml) runs the tests, replays the saved outcomes and exports the task packages. It then repeats the tests and audit inside Docker with networking disabled. See the [hosted build logs](https://github.com/Aniket1198/flightline-bench/actions) for the latest result. The JSON reports come from local runs. Harbor execution is still unverified.

## Provenance and scope

OpenAI Codex generated the implementation, synthetic fixtures, documentation and local test reports as an AI-assisted portfolio exercise. Public repositories used for conceptual research are linked in the discovery log. No upstream source code or flight records are included.

These are compact benchmark prototypes, with no certification for operational use, production task acceptance, long-horizon difficulty or independent human review. For a blind assessment, keep fresh tests and grading logic outside the participant workspace. The public solutions make this repository useful for inspection and practice.
