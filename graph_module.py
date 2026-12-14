"""
graph_module.py  -  Graph Coloring  (Owner: Nour Eldin Ahmed Galal)
Concepts: simple undirected graph G = (V, E), degree, Handshaking lemma
(sum of degrees = 2|E|), adjacency matrix, proper vertex coloring,
chromatic number χ(G), Welsh-Powell greedy algorithm and exact backtracking.
"""
from utils import header, sub, result, yes_no, ask, parse_set, parse_pairs, pause, green, bold, red

COLOR_NAMES = ["Red", "Green", "Blue", "Yellow", "Orange", "Purple",
               "Pink", "Brown", "Gray", "Cyan", "White", "Black"]


def build_graph(vertices, edges):
    adj = {v: set() for v in vertices}
    for a, b in edges:
        if a == b:
            continue                    # no self-loops in a simple graph
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    return adj


def degree(adj, v):
    return len(adj[v])


def edge_count(adj):
    return sum(len(n) for n in adj.values()) // 2


def welsh_powell(adj):
    """Greedy: sort vertices by degree (high -> low), give each colour to as many
    non-adjacent vertices as possible, then move to the next colour."""
    order = sorted(adj, key=lambda v: (-degree(adj, v), str(v)))
    colour = {}
    c = 0
    while len(colour) < len(adj):
        for v in order:
            if v not in colour and all(colour.get(n) != c for n in adj[v]):
                colour[v] = c
        c += 1
    return colour, order


def is_proper(adj, colour):
    return all(colour[a] != colour[b] for a in adj for b in adj[a])


def chromatic_number(adj, limit=12):
    """Exact χ(G) by backtracking (fine for small graphs, ≤ ~15 vertices)."""
    order = sorted(adj, key=lambda v: -degree(adj, v))

    def try_k(k):
        colour = {}

        def place(i):
            if i == len(order):
                return True
            v = order[i]
            for c in range(k):
                if all(colour.get(n) != c for n in adj[v]):
                    colour[v] = c
                    if place(i + 1):
                        return True
                    del colour[v]
            return False
        return colour if place(0) else None

    if not adj:
        return 0, {}
    for k in range(1, min(limit, len(adj)) + 1):
        sol = try_k(k)
        if sol is not None:
            return k, sol
    return None, None


def color_name(i):
    return COLOR_NAMES[i] if i < len(COLOR_NAMES) else f"Color{i + 1}"


def print_adjacency(adj):
    order = sorted(adj, key=str)
    print("      " + " ".join(bold(str(v)).ljust(3) for v in order))
    for a in order:
        print("   " + bold(str(a)).ljust(3) + " " + " ".join(
            (green("1") if b in adj[a] else "0").ljust(3) for b in order))


def run():
    header("MODULE 4 : GRAPH COLORING")
    print("Edges format: A-B, B-C   or   (A,B) (B,C)")
    V = parse_set(ask("Vertices", "A,B,C,D,E,F"))
    E = parse_pairs(ask("Edges", "A-B, A-C, B-C, B-D, C-D, D-E, E-F, C-E"))
    adj = build_graph(V, E)

    sub("Graph")
    result("|V| (vertices)", len(adj))
    result("|E| (edges)", edge_count(adj))
    print_adjacency(adj)

    sub("Degrees & Handshaking lemma")
    for v in sorted(adj, key=str):
        print(f"   deg({v}) = {degree(adj, v)}   neighbours: {', '.join(map(str, sorted(adj[v], key=str)))}")
    total = sum(degree(adj, v) for v in adj)
    result("Σ deg(v) = 2|E| ?", f"{total} = 2×{edge_count(adj)}  {yes_no(total == 2 * edge_count(adj))}")

    sub("Welsh-Powell greedy coloring")
    colour, order = welsh_powell(adj)
    result("Order by degree", " → ".join(map(str, order)))
    for v in sorted(adj, key=str):
        print(f"   {v} : {color_name(colour[v])}")
    used = len(set(colour.values()))
    result("Colours used (greedy)", used)
    result("Proper coloring (no edge same colour) ?", yes_no(is_proper(adj, colour)))

    sub("Exact chromatic number χ(G) (backtracking)")
    if len(adj) <= 15:
        k, sol = chromatic_number(adj)
        result("χ(G) =", k)
        groups = {}
        for v, c in sol.items():
            groups.setdefault(c, []).append(str(v))
        for c in sorted(groups):
            print(f"   {color_name(c):<7}: {', '.join(sorted(groups[c]))}")
        if used > k:
            print(red(f"   Greedy used {used} colours; optimum is {k}."))
        else:
            print(green("   Greedy result is optimal for this graph."))
    else:
        print("   Graph too large for exact search; greedy result shown above.")
    pause()


if __name__ == "__main__":
    run()
