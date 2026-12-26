import json

from store import write


def book(db, token, ops):
    canonical = json.dumps(ops, separators=(",", ":"))
    # Acquire the write lock before checking the receipt, including on retries.
    db.execute("BEGIN IMMEDIATE")
    try:
        prior = db.execute("SELECT message, answer FROM receipts WHERE token=?",
                           (token,)).fetchone()
        if prior:
            reply = prior[1] if prior[0] == canonical else "collision"
        else:
            db.execute("SAVEPOINT batch")
            reply = "ok"
            for op in ops:
                failure = write(db, op)
                if failure:
                    reply = failure
                    db.execute("ROLLBACK TO batch")
                    break
            db.execute("RELEASE batch")
            db.execute("INSERT INTO receipts VALUES(?,?,?)", (token, canonical, reply))
        db.execute("COMMIT")
        return reply
    except Exception:
        db.execute("ROLLBACK")
        raise
