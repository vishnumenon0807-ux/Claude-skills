#!/usr/bin/env python3
"""Small online-judge style runner for DSA practice.

Modes
  run      : run a solution on every tests/*.in and compare with the matching .out
  outputs  : run a reference solution on every tests/*.in and write the .out files
  compare  : run two solutions on every .in and report the first disagreement
             (used to cross-check the reference against a brute force)

Supported languages: py, cpp, c, java, js (picked from the file extension).

Examples
  python3 judge.py outputs --src ref.cpp --tests tests/
  python3 judge.py compare --src ref.cpp --other brute.py --tests stress/
  python3 judge.py run --src user.cpp --tests tests/ --time 2 --checker checker.py
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, time

def build(src, workdir):
    ext = os.path.splitext(src)[1].lower()
    if ext == ".py":
        return [sys.executable, src], None
    if ext == ".js":
        return ["node", src], None
    if ext in (".cpp", ".cc"):
        exe = os.path.join(workdir, "sol_" + str(abs(hash(src))))
        r = subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, src], capture_output=True, text=True)
        return ([exe], None) if r.returncode == 0 else (None, r.stderr)
    if ext == ".c":
        exe = os.path.join(workdir, "sol_" + str(abs(hash(src))))
        r = subprocess.run(["gcc", "-O2", "-o", exe, src, "-lm"], capture_output=True, text=True)
        return ([exe], None) if r.returncode == 0 else (None, r.stderr)
    if ext == ".java":
        text = open(src).read()
        m = re.search(r"public\s+(?:final\s+)?class\s+(\w+)", text)
        cls = m.group(1) if m else "Main"
        d = tempfile.mkdtemp(dir=workdir)
        shutil.copy(src, os.path.join(d, cls + ".java"))
        r = subprocess.run(["javac", os.path.join(d, cls + ".java")], capture_output=True, text=True)
        return (["java", "-Xss256m", "-cp", d, cls], None) if r.returncode == 0 else (None, r.stderr)
    return None, "unsupported extension " + ext

def execute(cmd, inp, limit):
    t = time.perf_counter()
    try:
        r = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return "TLE", "", "", limit
    el = time.perf_counter() - t
    if r.returncode != 0:
        return "RE", r.stdout, r.stderr[-2000:], el
    return "OK", r.stdout, r.stderr, el

def same(a, b, eps):
    x, y = a.split(), b.split()
    if len(x) != len(y):
        return False
    for p, q in zip(x, y):
        if p == q:
            continue
        if eps is None:
            return False
        try:
            if abs(float(p) - float(q)) > eps * max(1.0, abs(float(q))):
                return False
        except ValueError:
            return False
    return True

def check(checker_cmd, inp, out, exp, workdir):
    paths = []
    for name, data in (("in", inp), ("out", out), ("exp", exp)):
        p = os.path.join(workdir, "chk." + name)
        open(p, "w").write(data)
        paths.append(p)
    r = subprocess.run(checker_cmd + paths, capture_output=True, text=True, timeout=30)
    return r.returncode == 0, (r.stdout + r.stderr).strip()

def tests_in(folder):
    return sorted(glob.glob(os.path.join(folder, "*.in")),
                  key=lambda p: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p)])

def preview(s, n=300):
    s = s.strip()
    return s if len(s) <= n else s[:n] + f" ... ({len(s)} chars)"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["run", "outputs", "compare"])
    ap.add_argument("--src", required=True)
    ap.add_argument("--other", help="second solution for compare mode")
    ap.add_argument("--tests", required=True)
    ap.add_argument("--time", type=float, default=2.0, help="seconds per test")
    ap.add_argument("--eps", type=float, default=None, help="relative tolerance for floats")
    ap.add_argument("--checker", help="custom checker program: checker in out exp, exit 0 = accepted")
    ap.add_argument("--stop", action="store_true", help="stop at first failure")
    a = ap.parse_args()

    work = tempfile.mkdtemp()
    cmd, err = build(a.src, work)
    if cmd is None:
        print(json.dumps({"verdict": "CE", "error": err[-3000:]}, indent=1)); return
    files = tests_in(a.tests)
    if not files:
        print("no .in files in", a.tests); return

    if a.mode == "outputs":
        for f in files:
            st, out, er, el = execute(cmd, open(f).read(), max(a.time, 10))
            if st != "OK":
                print(f"reference failed on {f}: {st} {er[-500:]}"); sys.exit(1)
            open(f[:-3] + ".out", "w").write(out)
        print(f"wrote {len(files)} outputs"); return

    if a.mode == "compare":
        cmd2, err2 = build(a.other, work)
        if cmd2 is None:
            print("other CE:", err2); sys.exit(1)
        for f in files:
            inp = open(f).read()
            s1, o1, e1, _ = execute(cmd, inp, max(a.time, 10))
            s2, o2, e2, _ = execute(cmd2, inp, max(a.time, 10))
            if s1 != "OK" or s2 != "OK" or not same(o1, o2, a.eps):
                print(json.dumps({"mismatch": f, "input": preview(inp, 1000), "src": [s1, preview(o1)],
                                  "other": [s2, preview(o2)], "stderr": [e1[-300:], e2[-300:]]}, indent=1))
                sys.exit(1)
        print(f"agree on all {len(files)} inputs"); return

    chk = None
    if a.checker:
        chk, cerr = build(a.checker, work)
        if chk is None:
            print("checker CE:", cerr); sys.exit(1)
    results, worst = [], 0.0
    for f in files:
        name = os.path.basename(f)[:-3]
        inp = open(f).read()
        exp_path = f[:-3] + ".out"
        exp = open(exp_path).read() if os.path.exists(exp_path) else ""
        st, out, er, el = execute(cmd, inp, a.time)
        worst = max(worst, el)
        rec = {"test": name, "time": round(el, 3)}
        if st != "OK":
            rec["verdict"] = st
            if st == "RE": rec["stderr"] = er[-500:]
        else:
            ok, msg = check(chk, inp, out, exp, work) if chk else (same(out, exp, a.eps), "")
            rec["verdict"] = "AC" if ok else "WA"
            if not ok:
                rec.update(input=preview(inp), expected=preview(exp), got=preview(out))
                if msg: rec["checker"] = msg
        results.append(rec)
        if a.stop and rec["verdict"] != "AC":
            break
    passed = sum(r["verdict"] == "AC" for r in results)
    summary = {"passed": passed, "total": len(files), "max_time": round(worst, 3),
               "verdict": "AC" if passed == len(files) else next(r["verdict"] for r in results if r["verdict"] != "AC"),
               "failures": [r for r in results if r["verdict"] != "AC"],
               "per_test": [[r["test"], r["verdict"], r["time"]] for r in results]}
    print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    main()
