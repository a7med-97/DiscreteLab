"""
app.py  -  DiscreteLab graphical interface  (Team Leader: Ahmed Abdelbaky Ibrahim Abdelrahim)

Starts a small local web server (Python standard library only) and opens the
DiscreteLab window in your browser. Every calculation is done in Python by the
team's modules: sets_module, logic_module, relations_module, graph_module, scheduler.

Run:   python app.py          (then the browser opens automatically)
       python app.py --lan    (also open it from a phone on the same Wi-Fi)
Stop:  press Ctrl + C in the terminal
"""
import json
import os
import socket
import sys
import threading
import webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

import sets_module as S
import logic_module as L
import relations_module as R
import graph_module as G
import scheduler as SC
from utils import parse_set, parse_pairs, fmt_set

ROOT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ROOT, "web")


# ---------------------------------------------------------------- helpers
def show(x):
    """Element -> display string."""
    return str(x)


def sorted_list(s):
    try:
        return [show(x) for x in sorted(s)]
    except TypeError:
        return [show(x) for x in sorted(s, key=str)]


def pairs_list(rel):
    return [[show(a), show(b)] for a, b in sorted(rel, key=str)]


# ---------------------------------------------------------------- API: sets
def api_sets(d):
    U, A, B = parse_set(d.get("U", "")), parse_set(d.get("A", "")), parse_set(d.get("B", ""))
    if not A and not B:
        raise ValueError("Enter at least one element in A or B.")
    note = ""
    if not S.is_subset(A, U) or not S.is_subset(B, U):
        U = S.union(U, S.union(A, B))
        note = "U was extended so that A and B are subsets of it."
    inter = S.intersection(A, B)
    uni = S.union(A, B)
    lhs = S.complement(uni, U)
    rhs = S.intersection(S.complement(A, U), S.complement(B, U))
    prod = S.cartesian_product(A, B)
    pb = S.power_set(B)
    return {
        "note": note,
        "U": fmt_set(U), "A": fmt_set(A), "B": fmt_set(B),
        "venn": {"onlyA": sorted_list(S.difference(A, B)), "both": sorted_list(inter),
                 "onlyB": sorted_list(S.difference(B, A)), "outside": sorted_list(S.complement(uni, U))},
        "ops": [
            ["A ∪ B", "Union", fmt_set(uni)],
            ["A ∩ B", "Intersection", fmt_set(inter)],
            ["A − B", "Difference", fmt_set(S.difference(A, B))],
            ["B − A", "Difference", fmt_set(S.difference(B, A))],
            ["A ⊕ B", "Symmetric difference", fmt_set(S.symmetric_difference(A, B))],
            ["A'", "Complement of A", fmt_set(S.complement(A, U))],
            ["B'", "Complement of B", fmt_set(S.complement(B, U))],
        ],
        "checks": [
            ["|A| , |B|", f"{len(A)} , {len(B)}", None],
            ["A ⊆ B", "", S.is_subset(A, B)],
            ["B ⊆ A", "", S.is_subset(B, A)],
            ["A and B are disjoint", "", not inter],
            ["Inclusion–Exclusion  |A ∪ B| = |A| + |B| − |A ∩ B|",
             f"{len(uni)} = {len(A)} + {len(B)} − {len(inter)}", len(uni) == len(A) + len(B) - len(inter)],
            ["De Morgan  (A ∪ B)' = A' ∩ B'", f"{fmt_set(lhs)} = {fmt_set(rhs)}", lhs == rhs],
        ],
        "product": {"size": len(prod), "formula": f"{len(A)} × {len(B)} = {len(prod)}",
                    "items": [f"({show(a)}, {show(b)})" for a, b in sorted(prod, key=str)][:40]},
        "power": {"size": len(pb), "formula": f"2^{len(B)} = {len(pb)}",
                  "items": [fmt_set(s) if s else "∅" for s in pb][:64]},
    }


# ---------------------------------------------------------------- API: logic
def api_logic(d):
    expr = d.get("expr", "").strip()
    if not expr:
        raise ValueError("Enter a logical expression.")
    names, rows = L.truth_table(expr)
    if len(names) > 6:
        raise ValueError("Use at most 6 variables (64 rows).")
    dnf, cnf = L.dnf_cnf(names, rows)
    out = {"expr": expr, "vars": names,
           "rows": [[list(v), r] for v, r in rows],
           "kind": L.classify(rows), "trueRows": sum(1 for r in rows if r[1]),
           "dnf": dnf, "cnf": cnf}
    e1, e2 = d.get("e1", "").strip(), d.get("e2", "").strip()
    if e1 and e2:
        same, names2, r1, r2 = L.equivalent(e1, e2)
        out["equiv"] = {"e1": e1, "e2": e2, "same": same, "vars": names2,
                        "rows": [[list(a[0]), a[1], b[1]] for a, b in zip(r1, r2)]}
    return out


# ---------------------------------------------------------------- API: relations
def api_relations(d):
    A = parse_set(d.get("A", ""))
    if not A:
        raise ValueError("Enter the set A.")
    Rel = set(parse_pairs(d.get("R", "")))
    ignored = {p for p in Rel if p[0] not in A or p[1] not in A}
    Rel -= ignored
    order, M = R.matrix(A, Rel)
    refl, irr = R.is_reflexive(A, Rel), R.is_irreflexive(A, Rel)
    sym, anti, asym = R.is_symmetric(Rel), R.is_antisymmetric(Rel), R.is_asymmetric(Rel)
    trans = R.is_transitive(Rel)
    equiv, poset = refl and sym and trans, refl and anti and trans
    return {
        "A": fmt_set(A), "pairs": pairs_list(Rel), "size": len(Rel), "total": len(A) ** 2,
        "ignored": pairs_list(ignored),
        "order": [show(x) for x in order], "matrix": M,
        "props": [["Reflexive", "∀a : aRa", refl], ["Irreflexive", "∀a : not aRa", irr],
                  ["Symmetric", "aRb → bRa", sym], ["Antisymmetric", "aRb ∧ bRa → a = b", anti],
                  ["Asymmetric", "aRb → not bRa", asym], ["Transitive", "aRb ∧ bRc → aRc", trans]],
        "equivalence": equiv, "partialOrder": poset,
        "classes": [sorted_list(c) for c in R.equivalence_classes(A, Rel)] if equiv else [],
        "inverse": pairs_list(R.inverse(Rel)),
        "reflexiveClosure": pairs_list(R.reflexive_closure(A, Rel)),
        "symmetricClosure": pairs_list(R.symmetric_closure(Rel)),
        "transitiveClosure": pairs_list(R.transitive_closure(A, Rel)),
    }


# ---------------------------------------------------------------- API: graph
def graph_payload(adj):
    greedy, order = G.welsh_powell(adj)
    chi, best = G.chromatic_number(adj) if len(adj) <= 15 else (None, None)
    edges = sorted({tuple(sorted((show(a), show(b)))) for a in adj for b in adj[a]})
    total = sum(G.degree(adj, v) for v in adj)
    return {
        "vertices": sorted_list(adj.keys()),
        "edges": [list(e) for e in edges],
        "degrees": {show(v): G.degree(adj, v) for v in adj},
        "neighbours": {show(v): sorted_list(adj[v]) for v in adj},
        "handshake": {"sum": total, "edges": G.edge_count(adj), "ok": total == 2 * G.edge_count(adj)},
        "order": [show(v) for v in order],
        "greedy": {show(v): c for v, c in greedy.items()},
        "greedyCount": len(set(greedy.values())),
        "proper": G.is_proper(adj, greedy),
        "chi": chi,
        "optimal": {show(v): c for v, c in best.items()} if best else None,
        "colorNames": G.COLOR_NAMES,
    }


def api_graph(d):
    V = parse_set(d.get("V", ""))
    E = parse_pairs(d.get("E", ""))
    if not V and not E:
        raise ValueError("Enter vertices and edges.")
    adj = G.build_graph(V, E)
    if len(adj) > 26:
        raise ValueError("Use at most 26 vertices.")
    return graph_payload(adj)


# ---------------------------------------------------------------- API: scheduler
def api_schedule(d):
    courses = {}
    for line in d.get("courses", "").splitlines():
        if ":" in line:
            name, students = line.split(":", 1)
            if name.strip():
                courses[name.strip()] = {s.strip() for s in students.split(",") if s.strip()}
    if len(courses) < 2:
        raise ValueError("Enter at least 2 courses, one per line:  Course: student1, student2")
    Rel = SC.conflict_relation(courses)
    conflicts, seen = [], set()
    for a, b in sorted(Rel):
        if (b, a) not in seen:
            conflicts.append([a, b, sorted_list(S.intersection(courses[a], courses[b]))])
            seen.add((a, b))
    adj = G.build_graph(set(courses), list(Rel))
    g = graph_payload(adj)
    slot = g["optimal"] or g["greedy"]
    by_slot = {}
    for c, s in slot.items():
        by_slot.setdefault(s, []).append(c)
    slots = [{"slot": s + 1, "time": SC.SLOT_TIMES[s] if s < len(SC.SLOT_TIMES) else f"Slot {s + 1}",
              "courses": sorted(by_slot[s])} for s in sorted(by_slot)]
    return {
        "courses": [[c, sorted_list(st)] for c, st in courses.items()],
        "conflicts": conflicts,
        "symmetric": R.is_symmetric(Rel), "irreflexive": R.is_irreflexive(set(courses), Rel),
        "graph": g, "slots": slots, "slotOf": slot,
        "verified": SC.verify(Rel, slot),
    }


ROUTES = {"/api/sets": api_sets, "/api/logic": api_logic, "/api/relations": api_relations,
          "/api/graph": api_graph, "/api/schedule": api_schedule}


# ---------------------------------------------------------------- server
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=WEB, **kw)

    def log_message(self, *a):      # keep the terminal clean
        pass

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        fn = ROUTES.get(self.path)
        if not fn:
            return self._json(404, {"error": "Unknown endpoint"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            self._json(200, fn(data))
        except (ValueError, KeyError) as err:
            self._json(400, {"error": str(err) or "Invalid input"})
        except Exception as err:                       # never crash the app
            self._json(400, {"error": f"Invalid input: {err}"})


def free_port(start=8000):
    for port in range(start, start + 50):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("No free port found")


def lan_ip():
    """IP address of this computer on the local Wi-Fi network (no data is sent)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return None


def main():
    lan = "--lan" in sys.argv
    port = free_port()
    server = ThreadingHTTPServer(("0.0.0.0" if lan else "127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print("=" * 56)
    print("  DiscreteLab is running")
    print(f"  Open this link if the browser did not open:  {url}")
    if lan:
        ip = lan_ip()
        if ip:
            print(f"  On your phone (same Wi-Fi) open:  http://{ip}:{port}/")
        print("  If Windows asks, allow access on Private networks.")
    print("  Press Ctrl + C here to stop the program.")
    print("=" * 56)
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDiscreteLab stopped. Goodbye!")
        server.server_close()


if __name__ == "__main__":
    main()
