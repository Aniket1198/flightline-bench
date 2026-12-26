import { readFileSync } from "node:fs";

type Packet = [string, number, number, number | null];
type Request = { width: number; delay: number; events: Packet[] };
type Sample = { rev: number; value: number | null };
type Bucket = Map<string, Map<number, Sample>>;
type Window = [number, string, number, number, number, number, number];

/** Active buckets may be revised until their upper edge meets the watermark. */
class Recorder {
    width: number;
    delay: number;
    frontier = -Infinity;
    active = new Map<number, Bucket>();
    windows: Window[] = [];
    late = 0;
    stale = 0;

    constructor(width: number, delay: number) {
        this.width = width;
        this.delay = delay;
    }

    ingest([tail, time, rev, value]: Packet): void {
        const start = Math.floor(time / this.width) * this.width;
        if (start + this.width <= this.frontier) {
            this.late++;
            return;
        }
        let bucket = this.active.get(start);
        if (!bucket) {
            bucket = new Map();
            this.active.set(start, bucket);
        }
        let series = bucket.get(tail);
        if (!series) {
            series = new Map();
            bucket.set(tail, series);
        }
        const prior = series.get(time);
        if (prior && rev <= prior.rev) {
            this.stale++;
            return;
        }
        // A tombstone retains its revision until the window closes.
        series.set(time, { rev, value });
        const next = time - this.delay;
        if (next > this.frontier) {
            this.frontier = next;
            this.flush();
        }
    }

    flush(): void {
        const ready = [...this.active.keys()]
            .filter(t => t + this.width <= this.frontier)
            .sort((a, b) => a - b);
        for (const start of ready) {
            const bucket = this.active.get(start)!;
            for (const tail of [...bucket.keys()].sort()) {
                const entries = [...bucket.get(tail)!].sort(([a], [b]) => a - b);
                let sum = 0, count = 0, peak = -Infinity, last = 0, changes = 0;
                for (const [, { value }] of entries) {
                    if (value === null) continue;
                    if (count && (last < 0) !== (value < 0)) changes++;
                    peak = Math.max(peak, value);
                    sum += value;
                    last = value;
                    count++;
                }
                if (count) this.windows.push([start, tail, count, sum, peak, last, changes]);
            }
            this.active.delete(start);
        }
    }

    finish() {
        this.frontier = Infinity;
        this.flush();
        return { windows: this.windows, late: this.late, stale: this.stale };
    }
}

const request: Request = JSON.parse(readFileSync(0, "utf8"));
const recorder = new Recorder(request.width, request.delay);
for (const packet of request.events) recorder.ingest(packet);
console.log(JSON.stringify(recorder.finish()));
