# Discovery log

The starting point was a question about aviation software. How can a grader tell whether an implementation respects a continuous physical process when it sees only a finite transcript?

These public projects informed the problem selection. Their code, fixtures, branding and datasets are absent from the benchmark. The numbers below are design estimates on a five-point scale. A higher shortcut risk means a weaker proposal.

| Repository and idea | Complexity | Shortcut risk | Decision |
| --- | ---: | ---: | --- |
| [NASA DAIDALUS](https://github.com/nasa/daidalus), well-clear logic | 5 | 4 | Narrow to a synthetic cylinder intersection. A full port would need a detailed account of alert policies and operational assumptions. |
| [NIST FiPy](https://github.com/usnistgov/fipy), finite-volume PDEs | 4 | 2 | Accept a small reference-backed port. A full field and global conservation can be checked independently. |
| [FlightAware dump1090](https://github.com/flightaware/dump1090), Mode S decoding | 4 | 4 | Drop RF decoding. Start downstream with synthetic packets to isolate revision and time semantics. |

Two tasks came from the same operational setting. The ledger checks the difference between retrying an intent and replaying a transaction. Rotor checks whether a trained model remains useful after quantisation. It uses simulated order spectra without equipment identifiers or real flight records.

## Review history

* The quadratic baseline initially earned 5/6 by timing out only on the large workload. The baseline now ships as a separately named comparator with a distinct entry stub. The scoring rule still gives a correct small-case implementation its earned credit. A submission that simply substitutes the baseline can therefore receive substantial partial credit.
* Checking only the total plume mass would accept the wrong diffusion operator. The verifier checks every cell and separately checks that the scalar model conserves mass. In the two-column case the same cell pair shares two physical faces.
* A rotor classifier can predict the right labels with uniformly tiny logits. Requiring low log loss rejects that implementation. Consistently perfect macro-F1 also suggests these synthetic classes are easy to separate.
* Restart logic in the ledger can accidentally depend on an in-memory cache. The starter and solution reopen a real database. The separate eight-writer contention test exercises the reference implementation. The JSON verifier alone cannot certify a submitted program's storage or concurrency architecture.

## Limits and next experiments

The projects are small demonstrations. No claim is made that they qualify as long-horizon production tasks. The generators, grader and solutions are visible to anyone reading this repository. Fresh seeds vary inputs but cannot protect a published oracle. Real evaluation needs previously unseen task variants, a separate verifier trust domain, trace review and measured rollouts.

A next version could replace the single wind field with time-dependent face velocities, require conservative block restarts and add partition-invariance tests. For conflict, measure candidate-pair counts in a separately instrumented process, and include vertically crowded formations with short horizontal crossings.
