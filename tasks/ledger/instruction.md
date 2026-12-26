# Repair the hangar booking service

The starter contains an SQLite implementation split between main.py, store.py and book.py. An operator reports missing reservations, conflicting replies on retry and bay capacity lost at shift boundaries. Fix the service while keeping the module interface, durable SQLite storage and JSON protocol. Use only the Python 3.11+ standard library.

Read one JSON array. Null closes and reopens the database in the same working directory, without a reply. Every other entry is [token, operations]. Each operation is [asset, expectedRevision, bay, start, stop]. IDs are ASCII strings and times are integers. Nonempty slots are half-open, start < stop. Cancellation sets the last three fields to null.

1. Check the token first. The same token and operations return the original response even after a failed attempt or restart. Different operations using that token return "collision" and leave its receipt intact.
2. Apply operations sequentially against the state including earlier operations in this batch. An unseen asset has revision zero. A mismatched revision fails with "version". Next check for overlap with any *other* asset in this bay. Fail with "busy" on conflict.
3. A write replaces that asset's slot and increases its revision by one, even on cancellation. Stop at the first failure. Commit all operations or none. Store the reply even on failure. Concurrent requests must agree on one serial order.
4. Return {"replies":[...],"state":[...]} with one status per non-null request, "ok" on success. State is sorted by asset and contains [asset, revision, bay, start, stop], including cancellations.

Example

    [["x",[["A",0,"bay",2,5]]],null,["x",[["A",0,"bay",2,5]]],["y",[["B",0,"bay",5,9]]]]

Expected

    {"replies":["ok","ok","ok"],"state":[["A",1,"bay",2,5],["B",1,"bay",5,9]]}
