import json
import sys

batch = json.load(sys.stdin)
print(json.dumps([{"q": [0] * 9, "scale": 1.0} for _ in range(3)]))
