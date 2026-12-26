# Reviewing a submission

Each task is one working directory. The grading process compiles or invokes the single entry point and exchanges messages over standard streams. Graders never import candidate code. Local runs are for trusted software. No component in this repository is a security sandbox.

## What gets scored

| Task | Case groups | Independent check | Example of a defect |
| --- | ---: | --- | --- |
| Relay | 5 | Reconstruct full histories, then select surviving events | Accepting a correction at an already closed boundary |
| Plume | 5 | Cell-centric Python updates checked against global mass | Averaging diffusivity arithmetically |
| Conflict | 6 | Quadratic roots on dense sets and separated islands on a sparse set | Dropping a tangency during broad-phase pruning |
| Rotor | 4 | Host-side int8 inference on disjoint gains | Correct decisions with uninformative probabilities |
| Ledger | 5 | Functional copy-on-write model independent of SQLite | Forgetting the original failure receipt |

Each case contributes equal weight. All-or-nothing cases require exact structure, integer identity and numeric agreement within 1e-8 absolute or relative error on floating targets. Rotor gives partial credit using the formula in its specification. The grader rejects duplicate keys, non-finite numbers and malformed output, and reads at most 4 MiB plus one byte per result. A timeout or candidate error earns zero. A missing compiler is an infrastructure failure and should stop the run.

A mutation counts as caught only if it compiles, produces valid output for every case and loses credit. This separates semantic failures from broken builds. Mutation coverage refers to the listed defects only.

## Local reproduction

Run the commands from the repository root on Linux.

    make check
    make replay
    python3 -m bench.run plume --candidate tasks/plume/solution --seed 17
    python3 -m bench.run rotor --report out/new-rig.json
    make profile
    make export

The Linux toolchain is Python 3.11+, Node 24 and a C++20 compiler named g++. All Python modules use the standard library. A fresh random seed is the default for the command-line grader. The Makefile uses 314159 to reproduce the included evidence. Reports store the seed. Do not share a live seed with an evaluated agent.

## Packaging

The exporter creates a public archive for each solver and a private review archive containing an [instruction, environment, oracle and verifier](https://docs.harborframework.com/tasks/overview). A reviewer should inspect the Dockerfile and task.toml before using their installed version of Harbor. The generated verifier writes a scalar to /logs/verifier/reward.txt and an audit record to /logs/verifier/audit.json. Local layout tests use a temporary directory and standard Python. Running those tests does not exercise Docker or Harbor.

    docker build -t flightline-check .
    docker run --rm --network none flightline-check

The verifier's temporary directory and environment filtering reduce accidental cross-run state. They do not prevent hostile code from reading files available to the same OS user, spawning descendants or consuming disk. For adversarial evaluation, keep tests and expected values outside the solver container, use a disposable worker, enforce CPU, disk, process and memory quotas externally, and permit only an input and output channel. Never mount a credential or the Docker socket.

## Interpreting human review

Use one JSON object per line with a task key, unique trial identifier, agent name, fractional score and a human disposition. A schema example is below. It is illustrative and excluded from the saved evidence.

    {"task":"plume","trial":"example","agent":"example","score":0.4,"audit":"pending"}

    python3 -m tools.trials reviewed.jsonl

Run each report on a predeclared model and sampling setup. A judge_bug or shortcut requires repair. Infrastructure failures are excluded from the mean. Pending cases or fewer than five valid trials leave difficulty unclear. The five-trial floor is a local screening choice. A mean above 0.50 rejects the current variant under this policy. A lower score merely queues human review. Review the problem statement, possible ambiguity, code provenance, trajectories and shortcut evidence before any release. The committed trial summary contains zero model attempts.
