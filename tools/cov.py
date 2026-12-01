"""Offline coverage summary using only the standard library (CI uses coverage.py)."""
import os, sys, trace, unittest
sys.path.insert(0, os.getcwd())
tracer = trace.Trace(count=1, trace=0)
def run():
    suite = unittest.defaultTestLoader.discover("tests")
    return unittest.TextTestRunner(verbosity=0).run(suite)


res = tracer.runfunc(run)
counts = tracer.results().counts
tot_e = tot_h = 0
print(f"\n{'File':24}{'Stmts':>7}{'Miss':>7}{'Cover':>8}")
for f in sorted(os.listdir("app")):
    if not f.endswith(".py"):
        continue
    path = os.path.abspath(os.path.join("app", f))
    exe = set(trace._find_executable_linenos(path))
    hit = {l for (fn, l), n in counts.items() if fn == path and l in exe}
    tot_e += len(exe); tot_h += len(hit)
    print(f"app/{f:20}{len(exe):7}{len(exe)-len(hit):7}{100*len(hit)/max(1,len(exe)):7.0f}%")
print(f"{'TOTAL':24}{tot_e:7}{tot_e-tot_h:7}{100*tot_h/tot_e:7.0f}%")
sys.exit(0 if res.wasSuccessful() else 1)
