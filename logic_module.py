"""
logic_module.py  -  Boolean Logic  (Owner: Eslam Akram Khalil)
Concepts: propositions, logical connectives (NOT, AND, OR, XOR, ->, <->),
truth tables, tautology / contradiction / contingency, logical equivalence,
and the canonical forms DNF (sum of minterms) and CNF (product of maxterms).

Expression syntax:
    variables : single words  p  q  r  A  B ...
    NOT : ~  or  !  or  not          AND : &  or  and
    OR  : |  or  or                  XOR : ^  or  xor
    ->  : implies                    <-> : biconditional
Example: (p -> q) & p -> q
"""
from itertools import product
from utils import header, sub, result, ask, pause, green, red, yellow, bold

# Precedence (high -> low): NOT, AND, XOR, OR, ->, <->
_WORDS = {"not": "~", "and": "&", "or": "|", "xor": "^"}


def tokenize(expr):
    tokens, i = [], 0
    while i < len(expr):
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif expr.startswith("<->", i):
            tokens.append("<->"); i += 3
        elif expr.startswith("->", i):
            tokens.append("->"); i += 2
        elif ch in "~!&|^()":
            tokens.append("~" if ch == "!" else ch); i += 1
        elif ch.isalnum() or ch == "_":
            j = i
            while j < len(expr) and (expr[j].isalnum() or expr[j] == "_"):
                j += 1
            word = expr[i:j]
            low = word.lower()
            if low in _WORDS:
                tokens.append(_WORDS[low])
            elif low in ("true", "1"):
                tokens.append("T")
            elif low in ("false", "0"):
                tokens.append("F")
            else:
                tokens.append(word)
            i = j
        else:
            raise ValueError(f"Unknown symbol '{ch}'")
    return tokens


class Parser:
    """Recursive-descent parser -> nested tuples (an expression tree)."""

    def __init__(self, tokens):
        self.t, self.i = tokens, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, tok=None):
        cur = self.peek()
        if tok and cur != tok:
            raise ValueError(f"Expected '{tok}' but found '{cur}'")
        self.i += 1
        return cur

    def parse(self):
        node = self.bicond()
        if self.peek() is not None:
            raise ValueError(f"Unexpected '{self.peek()}'")
        return node

    def bicond(self):
        node = self.implies()
        while self.peek() == "<->":
            self.eat(); node = ("<->", node, self.implies())
        return node

    def implies(self):
        node = self.or_()
        if self.peek() == "->":                       # right-associative
            self.eat(); node = ("->", node, self.implies())
        return node

    def or_(self):
        node = self.xor()
        while self.peek() == "|":
            self.eat(); node = ("|", node, self.xor())
        return node

    def xor(self):
        node = self.and_()
        while self.peek() == "^":
            self.eat(); node = ("^", node, self.and_())
        return node

    def and_(self):
        node = self.not_()
        while self.peek() == "&":
            self.eat(); node = ("&", node, self.not_())
        return node

    def not_(self):
        if self.peek() == "~":
            self.eat(); return ("~", self.not_())
        return self.atom()

    def atom(self):
        tok = self.peek()
        if tok == "(":
            self.eat(); node = self.bicond(); self.eat(")"); return node
        if tok is None or tok in "&|^)" or tok in ("->", "<->"):
            raise ValueError("Missing operand")
        self.eat()
        if tok == "T": return ("const", True)
        if tok == "F": return ("const", False)
        return ("var", tok)


def parse(expr):
    return Parser(tokenize(expr)).parse()


def variables(node, acc=None):
    acc = set() if acc is None else acc
    if node[0] == "var":
        acc.add(node[1])
    elif node[0] != "const":
        for child in node[1:]:
            variables(child, acc)
    return acc


def evaluate(node, env):
    op = node[0]
    if op == "const": return node[1]
    if op == "var":   return env[node[1]]
    if op == "~":     return not evaluate(node[1], env)
    a, b = evaluate(node[1], env), evaluate(node[2], env)
    return {"&": a and b, "|": a or b, "^": a != b,
            "->": (not a) or b, "<->": a == b}[op]


def truth_table(expr_text, names=None):
    tree = parse(expr_text)
    names = names or sorted(variables(tree))
    rows = []
    for values in product([True, False], repeat=len(names)):
        env = dict(zip(names, values))
        rows.append((values, evaluate(tree, env)))
    return names, rows


def classify(rows):
    outs = [r[1] for r in rows]
    if all(outs): return "TAUTOLOGY"
    if not any(outs): return "CONTRADICTION"
    return "CONTINGENCY"


def dnf_cnf(names, rows):
    minterms, maxterms = [], []
    for values, out in rows:
        if out:
            minterms.append("(" + " & ".join(n if v else "~" + n for n, v in zip(names, values)) + ")")
        else:
            maxterms.append("(" + " | ".join("~" + n if v else n for n, v in zip(names, values)) + ")")
    dnf = " | ".join(minterms) if minterms else "F"
    cnf = " & ".join(maxterms) if maxterms else "T"
    return dnf, cnf


def equivalent(e1, e2):
    names = sorted(variables(parse(e1)) | variables(parse(e2)))
    _, r1 = truth_table(e1, names)
    _, r2 = truth_table(e2, names)
    return all(a[1] == b[1] for a, b in zip(r1, r2)), names, r1, r2


# ---------- console UI ----------
def print_table(expr, names, rows):
    tf = lambda v: green("T") if v else red("F")
    width = max(len(expr), 6)
    print("  " + " | ".join(bold(n.center(3)) for n in names) + " || " + bold(expr.center(width)))
    print("  " + "-" * (6 * len(names) + width + 3))
    for values, out in rows:
        cells = " | ".join(" " + tf(v) + " " for v in values)
        print("  " + cells + " || " + " " * (width // 2) + tf(out))


def run():
    header("MODULE 2 : BOOLEAN LOGIC")
    print("Operators: ~ (NOT)  & (AND)  | (OR)  ^ (XOR)  -> (IMPLIES)  <-> (IFF)")
    expr = ask("Enter a logical expression", "(p -> q) & p -> q")
    try:
        names, rows = truth_table(expr)
    except (ValueError, KeyError) as err:
        print(red(f"  Invalid expression: {err}")); pause(); return

    sub("Truth table")
    print_table(expr, names, rows)

    sub("Analysis")
    kind = classify(rows)
    colour = green if kind == "TAUTOLOGY" else red if kind == "CONTRADICTION" else yellow
    result("Variables", ", ".join(names))
    result("Number of rows = 2^n", f"2^{len(names)} = {len(rows)}")
    result("True rows", sum(1 for r in rows if r[1]))
    result("Classification", colour(kind))
    dnf, cnf = dnf_cnf(names, rows)
    result("DNF (sum of minterms)", "")
    print("    " + dnf)
    result("CNF (product of maxterms)", "")
    print("    " + cnf)

    sub("Logical equivalence test")
    e1 = ask("Expression 1", "~(p & q)")
    e2 = ask("Expression 2", "~p | ~q")
    try:
        same, names2, r1, r2 = equivalent(e1, e2)
    except (ValueError, KeyError) as err:
        print(red(f"  Invalid expression: {err}")); pause(); return
    tf = lambda v: "T" if v else "F"
    print("  " + "  ".join(n.center(3) for n in names2) + " | E1 | E2")
    for (vals, a), (_, b) in zip(r1, r2):
        print("  " + "  ".join(tf(v).center(3) for v in vals) + f" |  {tf(a)} |  {tf(b)}")
    result(f"{e1}  ≡  {e2} ?", green("EQUIVALENT") if same else red("NOT EQUIVALENT"))
    pause()


if __name__ == "__main__":
    run()
