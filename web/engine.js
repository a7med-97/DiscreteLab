/*
 * engine.js – DiscreteLab browser engine
 * The same algorithms as the Python modules (sets_module, logic_module, relations_module,
 * graph_module, scheduler), written in JavaScript so the online version (GitHub Pages, phone)
 * works without a Python server. When app.py is running, the page uses Python instead.
 */
(function () {
  "use strict";

  // ------------------------------------------------------------ helpers (utils.py)
  const isInt = s => /^-?\d+$/.test(s);
  const conv = s => (isInt(s.trim()) ? parseInt(s.trim(), 10) : s.trim());
  const key = x => (typeof x) + ":" + x;              // keeps 1 and "1" apart, like Python
  const pkey = (a, b) => key(a) + "|" + key(b);

  class PSet {                                        // a set that keeps Python-like values
    constructor(items) { this.m = new Map(); if (items) for (const x of items) this.add(x); }
    add(x) { this.m.set(key(x), x); return this; }
    has(x) { return this.m.has(key(x)); }
    get size() { return this.m.size; }
    values() { return [...this.m.values()]; }
    [Symbol.iterator]() { return this.m.values(); }
  }

  function pySorted(arr) {                            // sorted(s), falling back to key=str
    const a = [...arr];
    if (a.every(x => typeof x === "number")) return a.sort((x, y) => x - y);
    if (a.every(x => typeof x === "string")) return a.sort(cmpStr);
    return a.sort((x, y) => cmpStr(String(x), String(y)));
  }
  function cmpStr(x, y) { return x < y ? -1 : x > y ? 1 : 0; }
  const sortedByStr = arr => [...arr].sort((x, y) => cmpStr(String(x), String(y)));
  const repr = x => (typeof x === "number" ? String(x) : "'" + x + "'");
  const tupleRepr = (a, b) => "(" + repr(a) + ", " + repr(b) + ")";
  const sortedPairs = pairs => [...pairs].sort((p, q) => cmpStr(tupleRepr(p[0], p[1]), tupleRepr(q[0], q[1])));

  function parseSet(text) {
    text = String(text || "").trim().replace(/^[{}]+|[{}]+$/g, "");
    const out = new PSet();
    for (let part of text.replace(/ /g, ",").split(",")) { part = part.trim(); if (part) out.add(conv(part)); }
    return out;
  }
  function parsePairs(text) {
    text = String(text || "").replace(/\(\s*([^(),\s]+)\s*,\s*([^(),\s]+)\s*\)/g, " $1,$2 ");
    const cleaned = text.replace(/[();]/g, " "), tokens = [];
    for (let tok of cleaned.split(/\s+/)) {
      tok = tok.replace(/^,+|,+$/g, "");
      if (tok.includes("-") && tok.includes(",")) tokens.push(...tok.split(",").filter(Boolean));
      else if (tok) tokens.push(tok);
    }
    return tokens.map(tok => {
      const parts = tok.split(tok.includes("-") ? "-" : ",");
      if (parts.length !== 2 || !parts[0] || !parts[1]) throw new Error(`Invalid input: cannot read the pair '${tok}'`);
      return [conv(parts[0]), conv(parts[1])];
    });
  }
  const fmtSet = s => (s.size ? "{" + pySorted(s.values()).map(String).join(", ") + "}" : "∅ (empty set)");
  const show = x => String(x);
  const sortedList = s => pySorted([...s]).map(show);

  // ------------------------------------------------------------ sets_module.py
  const union = (a, b) => new PSet([...a, ...b]);
  const intersection = (a, b) => new PSet([...a].filter(x => b.has(x)));
  const difference = (a, b) => new PSet([...a].filter(x => !b.has(x)));
  const symDiff = (a, b) => union(difference(a, b), difference(b, a));
  const complement = (a, u) => difference(u, a);
  const isSubset = (a, b) => [...a].every(x => b.has(x));
  const eqSet = (a, b) => a.size === b.size && isSubset(a, b);
  function powerSet(a) {
    const items = sortedByStr([...a]), out = [];
    const comb = (start, r, cur) => {
      if (cur.length === r) { out.push(new PSet(cur)); return; }
      for (let i = start; i < items.length; i++) comb(i + 1, r, [...cur, items[i]]);
    };
    for (let r = 0; r <= items.length; r++) comb(0, r, []);
    return out;
  }

  function apiSets(d) {
    let U = parseSet(d.U), A = parseSet(d.A), B = parseSet(d.B);
    if (!A.size && !B.size) throw new Error("Enter at least one element in A or B.");
    let note = "";
    if (!isSubset(A, U) || !isSubset(B, U)) { U = union(U, union(A, B)); note = "U was extended so that A and B are subsets of it."; }
    const inter = intersection(A, B), uni = union(A, B);
    const lhs = complement(uni, U), rhs = intersection(complement(A, U), complement(B, U));
    const prod = [];
    for (const a of sortedByStr([...A])) for (const b of sortedByStr([...B])) prod.push([a, b]);
    const pb = powerSet(B);
    return {
      note, U: fmtSet(U), A: fmtSet(A), B: fmtSet(B),
      venn: { onlyA: sortedList(difference(A, B)), both: sortedList(inter), onlyB: sortedList(difference(B, A)), outside: sortedList(complement(uni, U)) },
      ops: [["A ∪ B", "Union", fmtSet(uni)], ["A ∩ B", "Intersection", fmtSet(inter)],
            ["A − B", "Difference", fmtSet(difference(A, B))], ["B − A", "Difference", fmtSet(difference(B, A))],
            ["A ⊕ B", "Symmetric difference", fmtSet(symDiff(A, B))],
            ["A'", "Complement of A", fmtSet(complement(A, U))], ["B'", "Complement of B", fmtSet(complement(B, U))]],
      checks: [["|A| , |B|", `${A.size} , ${B.size}`, null],
               ["A ⊆ B", "", isSubset(A, B)], ["B ⊆ A", "", isSubset(B, A)],
               ["A and B are disjoint", "", !inter.size],
               ["Inclusion–Exclusion  |A ∪ B| = |A| + |B| − |A ∩ B|", `${uni.size} = ${A.size} + ${B.size} − ${inter.size}`, uni.size === A.size + B.size - inter.size],
               ["De Morgan  (A ∪ B)' = A' ∩ B'", `${fmtSet(lhs)} = ${fmtSet(rhs)}`, eqSet(lhs, rhs)]],
      product: { size: prod.length, formula: `${A.size} × ${B.size} = ${prod.length}`,
                 items: sortedPairs(prod).map(([a, b]) => `(${show(a)}, ${show(b)})`).slice(0, 40) },
      power: { size: pb.length, formula: `2^${B.size} = ${pb.length}`, items: pb.map(s => (s.size ? fmtSet(s) : "∅")).slice(0, 64) },
    };
  }

  // ------------------------------------------------------------ logic_module.py
  const WORDS = { not: "~", and: "&", or: "|", xor: "^" };
  function tokenize(expr) {
    const t = []; let i = 0;
    while (i < expr.length) {
      const ch = expr[i];
      if (/\s/.test(ch)) i++;
      else if (expr.startsWith("<->", i)) { t.push("<->"); i += 3; }
      else if (expr.startsWith("->", i)) { t.push("->"); i += 2; }
      else if ("~!&|^()".includes(ch)) { t.push(ch === "!" ? "~" : ch); i++; }
      else if (/[A-Za-z0-9_]/.test(ch)) {
        let j = i; while (j < expr.length && /[A-Za-z0-9_]/.test(expr[j])) j++;
        const w = expr.slice(i, j), low = w.toLowerCase();
        if (low in WORDS) t.push(WORDS[low]);
        else if (low === "true" || low === "1") t.push("T");
        else if (low === "false" || low === "0") t.push("F");
        else t.push(w);
        i = j;
      } else throw new Error(`Unknown symbol '${ch}'`);
    }
    return t;
  }
  function parse(expr) {
    const t = tokenize(expr); let i = 0;
    const peek = () => (i < t.length ? t[i] : null);
    const eat = tok => { const c = peek(); if (tok && c !== tok) throw new Error(`Expected '${tok}' but found '${c === null ? "None" : c}'`); i++; return c; };
    const bicond = () => { let n = implies(); while (peek() === "<->") { eat(); n = ["<->", n, implies()]; } return n; };
    const implies = () => { let n = or(); if (peek() === "->") { eat(); n = ["->", n, implies()]; } return n; };
    const or = () => { let n = xor(); while (peek() === "|") { eat(); n = ["|", n, xor()]; } return n; };
    const xor = () => { let n = and(); while (peek() === "^") { eat(); n = ["^", n, and()]; } return n; };
    const and = () => { let n = not(); while (peek() === "&") { eat(); n = ["&", n, not()]; } return n; };
    const not = () => { if (peek() === "~") { eat(); return ["~", not()]; } return atom(); };
    const atom = () => {
      const tok = peek();
      if (tok === "(") { eat(); const n = bicond(); eat(")"); return n; }
      if (tok === null || ["&", "|", "^", ")", "->", "<->"].includes(tok)) throw new Error("Missing operand");
      eat();
      if (tok === "T") return ["const", true];
      if (tok === "F") return ["const", false];
      return ["var", tok];
    };
    const node = bicond();
    if (peek() !== null) throw new Error(`Unexpected '${peek()}'`);
    return node;
  }
  function variables(n, acc = new Set()) {
    if (n[0] === "var") acc.add(n[1]); else if (n[0] !== "const") n.slice(1).forEach(c => variables(c, acc));
    return acc;
  }
  function evaluate(n, env) {
    const op = n[0];
    if (op === "const") return n[1];
    if (op === "var") return env[n[1]];
    if (op === "~") return !evaluate(n[1], env);
    const a = evaluate(n[1], env), b = evaluate(n[2], env);
    return { "&": a && b, "|": a || b, "^": a !== b, "->": !a || b, "<->": a === b }[op];
  }
  function truthTable(expr, names) {
    const tree = parse(expr);
    names = names || [...variables(tree)].sort(cmpStr);
    const rows = [], n = names.length;
    for (let m = 0; m < (1 << n); m++) {
      const vals = names.map((_, k) => !((m >> (n - 1 - k)) & 1));   // True first, like itertools.product
      const env = {}; names.forEach((v, k) => (env[v] = vals[k]));
      rows.push([vals, evaluate(tree, env)]);
    }
    return [names, rows];
  }
  const classify = rows => (rows.every(r => r[1]) ? "TAUTOLOGY" : rows.some(r => r[1]) ? "CONTINGENCY" : "CONTRADICTION");
  function dnfCnf(names, rows) {
    const mins = [], maxs = [];
    for (const [v, out] of rows) {
      if (out) mins.push("(" + names.map((n, k) => (v[k] ? n : "~" + n)).join(" & ") + ")");
      else maxs.push("(" + names.map((n, k) => (v[k] ? "~" + n : n)).join(" | ") + ")");
    }
    return [mins.length ? mins.join(" | ") : "F", maxs.length ? maxs.join(" & ") : "T"];
  }
  function apiLogic(d) {
    const expr = String(d.expr || "").trim();
    if (!expr) throw new Error("Enter a logical expression.");
    const [names, rows] = truthTable(expr);
    if (names.length > 6) throw new Error("Use at most 6 variables (64 rows).");
    const [dnf, cnf] = dnfCnf(names, rows);
    const out = { expr, vars: names, rows: rows.map(r => [r[0], r[1]]), kind: classify(rows),
                  trueRows: rows.filter(r => r[1]).length, dnf, cnf };
    const e1 = String(d.e1 || "").trim(), e2 = String(d.e2 || "").trim();
    if (e1 && e2) {
      const names2 = [...new Set([...variables(parse(e1)), ...variables(parse(e2))])].sort(cmpStr);
      const r1 = truthTable(e1, names2)[1], r2 = truthTable(e2, names2)[1];
      out.equiv = { e1, e2, same: r1.every((r, k) => r[1] === r2[k][1]), vars: names2,
                    rows: r1.map((r, k) => [r[0], r[1], r2[k][1]]) };
    }
    return out;
  }

  // ------------------------------------------------------------ relations_module.py
  class Rel {
    constructor(pairs) { this.m = new Map(); (pairs || []).forEach(p => this.add(p[0], p[1])); }
    add(a, b) { this.m.set(pkey(a, b), [a, b]); }
    has(a, b) { return this.m.has(pkey(a, b)); }
    get size() { return this.m.size; }
    pairs() { return [...this.m.values()]; }
  }
  const isReflexive = (A, R) => [...A].every(a => R.has(a, a));
  const isIrreflexive = (A, R) => [...A].every(a => !R.has(a, a));
  const isSymmetric = R => R.pairs().every(([a, b]) => R.has(b, a));
  const isAntisymmetric = R => R.pairs().every(([a, b]) => !(R.has(b, a) && key(a) !== key(b)));
  const isAsymmetric = R => R.pairs().every(([a, b]) => !R.has(b, a));
  const isTransitive = R => R.pairs().every(([a, b]) => R.pairs().every(([c, d]) => key(b) !== key(c) || R.has(a, d)));
  const inverse = R => new Rel(R.pairs().map(([a, b]) => [b, a]));
  function matrix(A, R) {
    const order = sortedByStr([...A]);
    return [order, order.map(x => order.map(y => (R.has(x, y) ? 1 : 0)))];
  }
  function transitiveClosure(A, R) {
    const [order, M] = matrix(A, R), n = order.length;
    for (let k = 0; k < n; k++) for (let i = 0; i < n; i++) for (let j = 0; j < n; j++)
      M[i][j] = M[i][j] || (M[i][k] && M[k][j]) ? 1 : 0;
    const out = new Rel();
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (M[i][j]) out.add(order[i], order[j]);
    return out;
  }
  function equivalenceClasses(A, R) {
    const classes = [];
    for (const a of sortedByStr([...A])) {
      const cls = new PSet([...A].filter(b => R.has(a, b)));
      if (!classes.some(c => eqSet(c, cls))) classes.push(cls);
    }
    return classes;
  }
  const pairsList = R => sortedPairs(R.pairs()).map(([a, b]) => [show(a), show(b)]);

  function apiRelations(d) {
    const A = parseSet(d.A);
    if (!A.size) throw new Error("Enter the set A.");
    const all = new Rel(parsePairs(d.R)), R = new Rel(), ignored = new Rel();
    all.pairs().forEach(([a, b]) => (A.has(a) && A.has(b) ? R : ignored).add(a, b));
    const [order, M] = matrix(A, R);
    const refl = isReflexive(A, R), irr = isIrreflexive(A, R), sym = isSymmetric(R),
          anti = isAntisymmetric(R), asym = isAsymmetric(R), trans = isTransitive(R);
    const equiv = refl && sym && trans, poset = refl && anti && trans;
    const reflClosure = new Rel([...R.pairs(), ...[...A].map(a => [a, a])]);
    const symClosure = new Rel([...R.pairs(), ...inverse(R).pairs()]);
    return {
      A: fmtSet(A), pairs: pairsList(R), size: R.size, total: A.size ** 2, ignored: pairsList(ignored),
      order: order.map(show), matrix: M,
      props: [["Reflexive", "∀a : aRa", refl], ["Irreflexive", "∀a : not aRa", irr],
              ["Symmetric", "aRb → bRa", sym], ["Antisymmetric", "aRb ∧ bRa → a = b", anti],
              ["Asymmetric", "aRb → not bRa", asym], ["Transitive", "aRb ∧ bRc → aRc", trans]],
      equivalence: equiv, partialOrder: poset,
      classes: equiv ? equivalenceClasses(A, R).map(sortedList) : [],
      inverse: pairsList(inverse(R)), reflexiveClosure: pairsList(reflClosure),
      symmetricClosure: pairsList(symClosure), transitiveClosure: pairsList(transitiveClosure(A, R)),
    };
  }

  // ------------------------------------------------------------ graph_module.py
  const COLOR_NAMES = ["Red", "Green", "Blue", "Yellow", "Orange", "Purple", "Pink", "Brown", "Gray", "Cyan", "White", "Black"];
  function buildGraph(V, E) {                          // adjacency: Map key -> {v, nb: PSet}
    const adj = new Map();
    const ensure = v => { if (!adj.has(key(v))) adj.set(key(v), { v, nb: new PSet() }); return adj.get(key(v)); };
    [...V].forEach(ensure);
    for (const [a, b] of E) { if (key(a) === key(b)) continue; ensure(a).nb.add(b); ensure(b).nb.add(a); }
    return adj;
  }
  const deg = (adj, v) => adj.get(key(v)).nb.size;
  const verts = adj => [...adj.values()].map(o => o.v);
  const edgeCount = adj => verts(adj).reduce((s, v) => s + deg(adj, v), 0) / 2;
  function welshPowell(adj) {
    const order = verts(adj).sort((x, y) => deg(adj, y) - deg(adj, x) || cmpStr(String(x), String(y)));
    const colour = new Map(); let c = 0;
    while (colour.size < adj.size) {
      for (const v of order)
        if (!colour.has(key(v)) && [...adj.get(key(v)).nb].every(n => colour.get(key(n)) !== c)) colour.set(key(v), c);
      c++;
    }
    return [colour, order];
  }
  function chromaticNumber(adj, limit = 12) {
    const order = verts(adj).sort((x, y) => deg(adj, y) - deg(adj, x));
    if (!adj.size) return [0, new Map()];
    for (let k = 1; k <= Math.min(limit, adj.size); k++) {
      const colour = new Map();
      const place = i => {
        if (i === order.length) return true;
        const v = order[i];
        for (let c = 0; c < k; c++) {
          if ([...adj.get(key(v)).nb].every(n => colour.get(key(n)) !== c)) {
            colour.set(key(v), c);
            if (place(i + 1)) return true;
            colour.delete(key(v));
          }
        }
        return false;
      };
      if (place(0)) return [k, colour];
    }
    return [null, null];
  }
  function graphPayload(adj) {
    const [greedy, order] = welshPowell(adj);
    const [chi, best] = adj.size <= 15 ? chromaticNumber(adj) : [null, null];
    const vs = verts(adj), byKey = new Map(vs.map(v => [key(v), v]));
    const toObj = m => { const o = {}; for (const [k, c] of m) o[show(byKey.get(k))] = c; return o; };
    const edgeSet = new Map();
    for (const v of vs) for (const n of adj.get(key(v)).nb) { const e = [show(v), show(n)].sort(cmpStr); edgeSet.set(e.join("\u0000"), e); }
    const edges = [...edgeSet.values()].sort((p, q) => cmpStr(p[0], q[0]) || cmpStr(p[1], q[1]));
    const total = vs.reduce((s, v) => s + deg(adj, v), 0), m = edgeCount(adj);
    const degrees = {}, neighbours = {};
    vs.forEach(v => { degrees[show(v)] = deg(adj, v); neighbours[show(v)] = sortedList(adj.get(key(v)).nb); });
    const proper = vs.every(a => [...adj.get(key(a)).nb].every(b => greedy.get(key(a)) !== greedy.get(key(b))));
    return {
      vertices: pySorted(vs).map(show), edges, degrees, neighbours,
      handshake: { sum: total, edges: m, ok: total === 2 * m },
      order: order.map(show), greedy: toObj(greedy), greedyCount: new Set(greedy.values()).size, proper,
      chi, optimal: best && best.size ? toObj(best) : null, colorNames: COLOR_NAMES,
    };
  }
  function apiGraph(d) {
    const V = parseSet(d.V), E = parsePairs(d.E);
    if (!V.size && !E.length) throw new Error("Enter vertices and edges.");
    const adj = buildGraph(V, E);
    if (adj.size > 26) throw new Error("Use at most 26 vertices.");
    return graphPayload(adj);
  }

  // ------------------------------------------------------------ scheduler.py
  const SLOT_TIMES = ["Sun 09:00", "Sun 13:00", "Mon 09:00", "Mon 13:00", "Tue 09:00",
                      "Tue 13:00", "Wed 09:00", "Wed 13:00", "Thu 09:00", "Thu 13:00"];
  function apiSchedule(d) {
    const courses = new Map();
    for (const line of String(d.courses || "").split(/\r?\n/)) {
      const i = line.indexOf(":");
      if (i < 0) continue;
      const name = line.slice(0, i).trim();
      if (name) courses.set(name, new PSet(line.slice(i + 1).split(",").map(s => s.trim()).filter(Boolean)));
    }
    if (courses.size < 2) throw new Error("Enter at least 2 courses, one per line:  Course: student1, student2");
    const names = [...courses.keys()], R = new Rel();
    for (const a of names) for (const b of names) if (a !== b && intersection(courses.get(a), courses.get(b)).size) R.add(a, b);
    const conflicts = [], seen = new Rel();
    for (const [a, b] of sortedPairs(R.pairs())) {
      if (!seen.has(b, a)) { conflicts.push([a, b, sortedList(intersection(courses.get(a), courses.get(b)))]); seen.add(a, b); }
    }
    const adj = buildGraph(new PSet(names), R.pairs());
    const g = graphPayload(adj), slot = g.optimal || g.greedy, bySlot = new Map();
    for (const [c, s] of Object.entries(slot)) { if (!bySlot.has(s)) bySlot.set(s, []); bySlot.get(s).push(c); }
    const slots = [...bySlot.keys()].sort((x, y) => x - y).map(s => ({
      slot: s + 1, time: s < SLOT_TIMES.length ? SLOT_TIMES[s] : `Slot ${s + 1}`, courses: bySlot.get(s).sort(cmpStr) }));
    const verified = names.every(x => names.every(y => !R.has(x, y) || slot[x] !== slot[y]));
    return {
      courses: names.map(c => [c, sortedList(courses.get(c))]), conflicts,
      symmetric: isSymmetric(R), irreflexive: isIrreflexive(new PSet(names), R),
      graph: g, slots, slotOf: slot, verified,
    };
  }

  window.DiscreteEngine = {
    "/api/sets": apiSets, "/api/logic": apiLogic, "/api/relations": apiRelations,
    "/api/graph": apiGraph, "/api/schedule": apiSchedule,
  };
})();
