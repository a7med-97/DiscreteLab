"""
relations_module.py  -  Relations  (Owner: Ibrahim Gaber Ibrahim Eleissawy)
Concepts: a relation R on a set A is a subset of A × A.
Properties: reflexive, irreflexive, symmetric, antisymmetric, asymmetric, transitive.
Special relations: equivalence relation (-> equivalence classes / partition)
and partial order (-> poset). Also: matrix representation, inverse relation,
reflexive / symmetric / transitive closures (Warshall's algorithm).
"""
from utils import header, sub, result, yes_no, ask, parse_set, parse_pairs, fmt_set, pause, green, bold


def is_reflexive(A, R):     return all((a, a) in R for a in A)
def is_irreflexive(A, R):   return all((a, a) not in R for a in A)
def is_symmetric(R):        return all((b, a) in R for a, b in R)
def is_antisymmetric(R):    return all(not ((b, a) in R and a != b) for a, b in R)
def is_asymmetric(R):       return all((b, a) not in R for a, b in R)


def is_transitive(R):
    return all((a, d) in R for a, b in R for c, d in R if b == c)


def inverse(R):
    return {(b, a) for a, b in R}


def matrix(A, R):
    order = sorted(A, key=str)
    return order, [[1 if (x, y) in R else 0 for y in order] for x in order]


def reflexive_closure(A, R):
    return set(R) | {(a, a) for a in A}


def symmetric_closure(R):
    return set(R) | inverse(R)


def transitive_closure(A, R):
    """Warshall's algorithm on the Boolean matrix."""
    order, M = matrix(A, R)
    n = len(order)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                M[i][j] = M[i][j] or (M[i][k] and M[k][j])
    return {(order[i], order[j]) for i in range(n) for j in range(n) if M[i][j]}


def equivalence_classes(A, R):
    classes = []
    for a in sorted(A, key=str):
        cls = {b for b in A if (a, b) in R}
        if cls not in classes:
            classes.append(cls)
    return classes


def fmt_rel(R):
    return "{" + ", ".join(f"({a},{b})" for a, b in sorted(R, key=str)) + "}" if R else "∅"


def print_matrix(A, R):
    order, M = matrix(A, R)
    print("      " + "  ".join(bold(str(x)) for x in order))
    for x, row in zip(order, M):
        print("   " + bold(str(x)).rjust(3) + "  " + "  ".join(green("1") if v else "0" for v in row))


def run():
    header("MODULE 3 : RELATIONS")
    print("Pairs format: (1,2) (2,3)   or   1-2, 2-3")
    A = parse_set(ask("Set A", "1,2,3,4"))
    R = set(parse_pairs(ask("Relation R on A",
                            "(1,1) (2,2) (3,3) (4,4) (1,2) (2,1) (3,4) (4,3)")))
    bad = {p for p in R if p[0] not in A or p[1] not in A}
    if bad:
        print(f"  Warning: pairs outside A×A ignored: {fmt_rel(bad)}")
        R -= bad

    sub("Input")
    result("A =", fmt_set(A))
    result("R =", fmt_rel(R))
    result("|R| out of |A×A|", f"{len(R)} / {len(A) ** 2}")

    sub("Matrix representation M_R")
    print_matrix(A, R)

    sub("Properties")
    refl, irr = is_reflexive(A, R), is_irreflexive(A, R)
    sym, anti, asym = is_symmetric(R), is_antisymmetric(R), is_asymmetric(R)
    trans = is_transitive(R)
    result("Reflexive     (∀a: aRa)", yes_no(refl))
    result("Irreflexive   (∀a: not aRa)", yes_no(irr))
    result("Symmetric     (aRb → bRa)", yes_no(sym))
    result("Antisymmetric (aRb ∧ bRa → a=b)", yes_no(anti))
    result("Asymmetric    (aRb → not bRa)", yes_no(asym))
    result("Transitive    (aRb ∧ bRc → aRc)", yes_no(trans))

    sub("Type of relation")
    equiv = refl and sym and trans
    poset = refl and anti and trans
    result("Equivalence relation ?", yes_no(equiv))
    result("Partial order ?", yes_no(poset))
    if equiv:
        classes = equivalence_classes(A, R)
        result("Equivalence classes (partition)", "  ".join(fmt_set(c) for c in classes))

    sub("Derived relations")
    result("Inverse R⁻¹", fmt_rel(inverse(R)))
    if not refl:
        result("Reflexive closure", fmt_rel(reflexive_closure(A, R)))
    if not sym:
        result("Symmetric closure", fmt_rel(symmetric_closure(R)))
    if not trans:
        result("Transitive closure (Warshall)", fmt_rel(transitive_closure(A, R)))
    if refl and sym and trans:
        print("  R is already reflexive, symmetric and transitive: all closures equal R.")
    pause()


if __name__ == "__main__":
    run()
