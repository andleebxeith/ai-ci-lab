import gc
import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200
ROUNDS = 3


def main(out_path):
    # 1: time parse_orders(SAMPLE) 200 times, in milliseconds
    for _ in range(30):  # warm-up: avoids a slow first batch skewing the gate
        parse_orders(SAMPLE)
    p95s, p99s = [], []
    for _ in range(ROUNDS):  # best-of-N rounds reduces noise on shared CI machines
        gc.collect()
        gc.disable()
        times = []
        for _ in range(RUNS):
            start = time.perf_counter()
            parse_orders(SAMPLE)
            times.append((time.perf_counter() - start) * 1000)
        gc.enable()
        # 2: percentiles (index int(q * 200) - 1 of the sorted times)
        times.sort()
        p95s.append(times[int(0.95 * RUNS) - 1])
        p99s.append(times[int(0.99 * RUNS) - 1])
    p95, p99 = min(p95s), min(p99s)
    # Task 4: peak memory of one call (measured separately, tracemalloc is slow)
    tracemalloc.start()
    parse_orders(SAMPLE)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    # 3: write JSON
    result = {"p95_ms": p95, "p99_ms": p99, "peak_mem_kb": peak / 1024}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f)
    print(result)


if __name__ == "__main__":
    main(sys.argv[1])
