"""
scheduler.py  -  Smart Exam Scheduler  (Owner: Ahmed Abdelbaky - Team Leader)
The real-world application that joins all four modules together:

  1. SETS      : each course = the set of students enrolled in it.
                 Two courses conflict  <=>  their sets intersect (A ∩ B ≠ ∅).
  2. RELATIONS : "conflicts with" is a relation on the set of courses.
                 It is checked to be symmetric and irreflexive (a simple graph).
  3. GRAPHS    : courses = vertices, conflicts = edges  -> the conflict graph.
                 Coloring it: each colour = one exam time slot.
                 χ(G) = minimum number of exam slots needed.
  4. LOGIC     : the final timetable is verified with the proposition
                 ∀ courses x,y : conflict(x,y) -> slot(x) ≠ slot(y)
"""
from utils import header, sub, result, yes_no, ask, pause, fmt_set, green, red, bold, cyan
from sets_module import intersection
from relations_module import is_symmetric, is_irreflexive
from graph_module import build_graph, welsh_powell, chromatic_number, edge_count

DEMO = {
    "Math":        {"Ahmed", "Mohanad", "Eslam", "Sara"},
    "Physics":     {"Ahmed", "Ibrahim", "Mona"},
    "Programming": {"Mohanad", "Nour", "Mona"},
    "English":     {"Eslam", "Ibrahim", "Omar"},
    "Discrete":    {"Nour", "Sara", "Omar"},
    "Arabic":      {"Laila", "Youssef"},
}

SLOT_TIMES = ["Sun 09:00", "Sun 13:00", "Mon 09:00", "Mon 13:00", "Tue 09:00",
              "Tue 13:00", "Wed 09:00", "Wed 13:00", "Thu 09:00", "Thu 13:00"]


def read_courses():
    print("Enter one course per line as   Course: student1, student2, ...")
    print("Leave the first line empty to load the demo data.")
    courses = {}
    while True:
        try:
            line = input("  > ").strip()
        except EOFError:
            line = ""
        if not line:
            break
        if ":" not in line:
            print(red("    format must be  Course: names")); continue
        name, students = line.split(":", 1)
        courses[name.strip()] = {s.strip() for s in students.split(",") if s.strip()}
    return courses or {k: set(v) for k, v in DEMO.items()}


def conflict_relation(courses):
    R = set()
    for a in courses:
        for b in courses:
            if a != b and intersection(courses[a], courses[b]):
                R.add((a, b))
    return R


def verify(R, slot):
    """Logic check: for every pair (x,y): conflict(x,y) -> slot(x) != slot(y)."""
    return all((not ((x, y) in R)) or slot[x] != slot[y] for x in slot for y in slot)


def run():
    header("MODULE 5 : SMART EXAM SCHEDULER (APPLICATION)")
    courses = read_courses()

    sub("Step 1 - SETS: students of each course")
    for c, s in courses.items():
        print(f"   {bold(c):<22} = {fmt_set(s)}")

    sub("Step 2 - RELATIONS: conflict relation (shared students)")
    R = conflict_relation(courses)
    shown = set()
    for a, b in sorted(R):
        if (b, a) not in shown:
            common = fmt_set(intersection(courses[a], courses[b]))
            print(f"   {a:<12} ↔  {b:<12} common: {common}")
            shown.add((a, b))
    result("Relation is symmetric ?", yes_no(is_symmetric(R)))
    result("Relation is irreflexive ?", yes_no(is_irreflexive(set(courses), R)))

    sub("Step 3 - GRAPH COLORING: conflict graph")
    adj = build_graph(set(courses), list(R))
    result("Vertices (courses)", len(adj))
    result("Edges (conflicts)", edge_count(adj))
    greedy, _ = welsh_powell(adj)
    k, best = chromatic_number(adj) if len(adj) <= 15 else (None, None)
    slot = best if best else greedy
    result("Slots by Welsh-Powell", len(set(greedy.values())))
    if k:
        result("Minimum slots χ(G)", k)

    sub("Final exam timetable")
    by_slot = {}
    for c, s in slot.items():
        by_slot.setdefault(s, []).append(c)
    for s in sorted(by_slot):
        when = SLOT_TIMES[s] if s < len(SLOT_TIMES) else f"Slot {s + 1}"
        print(f"   {cyan(f'Slot {s + 1}')}  ({when}) : {green(', '.join(sorted(by_slot[s])))}")

    sub("Step 4 - LOGIC: verification")
    print("   Proposition: ∀x,y  conflict(x,y) → slot(x) ≠ slot(y)")
    ok = verify(R, slot)
    result("Proposition is TRUE (no student has 2 exams together) ?", yes_no(ok))
    pause()


if __name__ == "__main__":
    run()
