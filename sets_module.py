"""
sets_module.py  -  Set Operations  (Owner: Mohanad Abdelaziz Mohamed Abozeid)
Concepts: union, intersection, difference, symmetric difference, complement,
subset / proper subset, disjoint sets, cardinality, Cartesian product, power set,
and the Inclusion-Exclusion principle |A ∪ B| = |A| + |B| - |A ∩ B|.
"""
from itertools import combinations
from utils import header, sub, result, yes_no, ask, parse_set, fmt_set, pause


# ---------- core operations (implemented by hand, not only with Python operators) ----------
def union(a, b):
    out = set(a)
    for x in b:
        out.add(x)
    return out


def intersection(a, b):
    return {x for x in a if x in b}


def difference(a, b):
    return {x for x in a if x not in b}


def symmetric_difference(a, b):
    return union(difference(a, b), difference(b, a))


def complement(a, universe):
    return difference(universe, a)


def is_subset(a, b):
    return all(x in b for x in a)


def cartesian_product(a, b):
    return {(x, y) for x in sorted(a, key=str) for y in sorted(b, key=str)}


def power_set(a):
    items = sorted(a, key=str)
    return [set(c) for r in range(len(items) + 1) for c in combinations(items, r)]


# ---------- console UI ----------
def run():
    header("MODULE 1 : SET OPERATIONS")
    print("Enter elements separated by commas. Press Enter to use the demo values.")
    U = parse_set(ask("Universal set U", "1,2,3,4,5,6,7,8,9,10"))
    A = parse_set(ask("Set A", "1,2,3,4,5"))
    B = parse_set(ask("Set B", "4,5,6,7"))

    if not is_subset(A, U) or not is_subset(B, U):
        U = union(U, union(A, B))
        print("  (U extended so that A and B are subsets of it)")

    sub("Input")
    result("U =", fmt_set(U))
    result("A =", fmt_set(A))
    result("B =", fmt_set(B))

    sub("Basic operations")
    result("A ∪ B  (Union)", fmt_set(union(A, B)))
    result("A ∩ B  (Intersection)", fmt_set(intersection(A, B)))
    result("A − B  (Difference)", fmt_set(difference(A, B)))
    result("B − A  (Difference)", fmt_set(difference(B, A)))
    result("A ⊕ B  (Symmetric difference)", fmt_set(symmetric_difference(A, B)))
    result("A'     (Complement of A in U)", fmt_set(complement(A, U)))
    result("B'     (Complement of B in U)", fmt_set(complement(B, U)))

    sub("Relationships between sets")
    result("|A| , |B|", f"{len(A)} , {len(B)}")
    result("A ⊆ B ?", yes_no(is_subset(A, B)))
    result("B ⊆ A ?", yes_no(is_subset(B, A)))
    result("A = B ?", yes_no(A == B))
    result("A and B disjoint (A ∩ B = ∅) ?", yes_no(not intersection(A, B)))

    sub("Inclusion-Exclusion check")
    left = len(union(A, B))
    right = len(A) + len(B) - len(intersection(A, B))
    result("|A ∪ B|", left)
    result("|A| + |B| − |A ∩ B|", f"{len(A)} + {len(B)} − {len(intersection(A, B))} = {right}")
    result("Principle verified ?", yes_no(left == right))

    sub("De Morgan's law check")
    lhs = complement(union(A, B), U)
    rhs = intersection(complement(A, U), complement(B, U))
    result("(A ∪ B)'", fmt_set(lhs))
    result("A' ∩ B'", fmt_set(rhs))
    result("(A ∪ B)' = A' ∩ B' ?", yes_no(lhs == rhs))

    sub("Cartesian product A × B")
    prod = cartesian_product(A, B)
    result("|A × B| = |A|·|B|", f"{len(A)} × {len(B)} = {len(prod)}")
    preview = sorted(prod, key=str)[:8]
    print("   ", ", ".join(str(p) for p in preview), "..." if len(prod) > 8 else "")

    sub("Power set P(B)")
    pb = power_set(B)
    result("|P(B)| = 2^|B|", f"2^{len(B)} = {len(pb)}")
    print("   ", ", ".join(fmt_set(s) if s else "∅" for s in pb))
    pause()


if __name__ == "__main__":
    run()
