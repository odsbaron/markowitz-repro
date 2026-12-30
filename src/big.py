import gc
import sys
import time

from common import R, cp, peak_rss_mb

# common adds the pinned experiments directory to the import path.
# isort: split
import scaling_large as sl

N, K, num = map(int, sys.argv[1:4])
method = sys.argv[4]
threads = int(sys.argv[5])
orig = cp.Problem.solve


def solve(self, *a, **kw):
    return orig(self, *a, **kw, direct_solve_method=method, max_threads=threads)


cp.Problem.solve = solve
f = R / f"big_{N}_{K}_{method}_{threads}.csv"
if not f.exists():
    f.write_text("n,k,rep,solver_sec,wall_sec,status,iters,rss_MB\n")
for rep in range(len(f.read_text().splitlines()), num + 1):
    t = time.monotonic()
    p = sl.run_scaling(N, K)
    row = f"{N},{K},{rep},{p.solver_stats.solve_time},{time.monotonic() - t},{p.status},{p.solver_stats.num_iters},{peak_rss_mb():.1f}"
    print(row, flush=True)
    with f.open("a") as g:
        g.write(row + "\n")
    del p
    gc.collect()
