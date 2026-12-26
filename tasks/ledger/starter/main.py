import json
import sys

from book import book
from store import connect, snapshot


def replay(messages):
    db = connect()
    replies = []
    try:
        for item in messages:
            if item is None:
                db.close()
                db = connect()
            else:
                token, ops = item
                replies.append(book(db, token, ops))
        return {"replies": replies, "state": snapshot(db)}
    finally:
        db.close()


if __name__ == "__main__":
    print(json.dumps(replay(json.load(sys.stdin))))
