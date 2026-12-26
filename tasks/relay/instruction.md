# Replay a flight recorder with late corrections

Implement main.ts for Node 24. Read a single JSON object on stdin. Write one JSON object to stdout.

Each packet is [tail, time, revision, value] in arrival order. Tail identifiers are uppercase ASCII. Times and revisions are nonnegative integers. Values are signed integers or null for deletion. Width is positive. Delay is nonnegative. All arithmetic fits safe JS integers.

* Use half-open windows aligned at zero, shared by all aircraft. The watermark before an arrival equals the largest prior timestamp minus delay. Initially it is negative infinity.
* Count a packet as late if its window end is at or below that watermark. Otherwise the highest revision per (tail, time) wins, keeping the first on ties. Count discarded incoming revisions as stale. A deletion still has a revision.
* At every advance, retire closed windows. Flush the remainder at EOF. Retain only open-window state plus output. The judge checks functional results. Memory use needs separate review.
* Emit [start, tail, count, sum, maximum, last, changes] for each nonempty window and tail, ordered by start then ASCII tail. Last and changes use event time. Changes counts adjacent switches between negative and nonnegative after deleting nulls.

Example input

    {"width":10,"delay":2,"events":[["B",3,0,0],["B",1,0,-5],["B",3,0,7],["A",12,1,null],["B",3,4,8]]}

Expected output

    {"windows":[[0,"B",2,-5,0,0,1]],"late":1,"stale":1}
