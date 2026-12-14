# DiscreteLab – Discrete Structures Toolkit + Smart Exam Scheduler

**Horus University – Egypt · Faculty of Artificial Intelligence · Discrete Structures Applied Project**

DiscreteLab is a Python program with a graphical interface that applies the main ideas of Discrete Structures.
Four modules show **Set Operations**, **Boolean Logic**, **Relations** and **Graph Coloring** step by step, and a
fifth module, the **Smart Exam Scheduler**, uses all four together to build an exam timetable with no clashes.

### ▶ Live demo (opens on any phone or computer): **https://a7med-97.github.io/DiscreteLab/**

![Home](docs/screenshots/01_home.png)

---

## Team

| # | Name | Student ID | Program | Part |
|---|------|-----------|---------|------|
| 1 | **Ahmed Abdelbaky Ibrahim Abdelrahim** (Team Leader) | 82611148 | Cyber Security | Interface (`app.py`) + Exam Scheduler (`scheduler.py`) |
| 2 | Mohanad Abdelaziz Mohamed Abozeid | 8261864 | Cyber Security | Set Operations (`sets_module.py`) |
| 3 | Eslam Akram Khalil | 8261684 | Cyber Security | Boolean Logic (`logic_module.py`) |
| 4 | Ibrahim Gaber Ibrahim Eleissawy | 82611158 | Cyber Security | Relations (`relations_module.py`) |
| 5 | Nour Eldin Ahmed Galal | 82611150 | Data Science | Graph Coloring (`graph_module.py`) |

---

## How to run

**Requirements:** Python 3.8 or newer. Nothing else to install: the project uses the Python standard library only.

```bash
# 1. Download the project (green "Code" button → Download ZIP) and unzip it, or:
git clone https://github.com/a7med-97/DiscreteLab.git
cd DiscreteLab

# 2. Start the graphical interface
python app.py
```

The browser opens DiscreteLab automatically. If it does not, open the link printed in the terminal
(usually `http://127.0.0.1:8000/`). Press **Ctrl + C** in the terminal to stop the program.

- **Windows:** you can also double-click `run_windows.bat`.
- **macOS / Linux:** run `python3 app.py` or `sh run_mac_linux.sh`.
- **Console version:** `python main.py` runs the same five modules in the terminal.

### Open it on a phone

- **Online (no laptop needed):** open **https://a7med-97.github.io/DiscreteLab/** on the phone. This online version
  runs the same algorithms in the browser (`web/engine.js`).
- **From the laptop on the same Wi-Fi:** run `python app.py --lan`, then open the `http://192.168.x.x:8000/` link it
  prints on the phone. Here every calculation is done by the Python modules. If Windows asks, allow access on
  private networks.

---

## Features

### 1. Set Operations
Union, intersection, difference, symmetric difference, complement, Cartesian product and power set, with a live
**Venn diagram**. Automatically verifies the Inclusion–Exclusion principle and De Morgan's law.

![Sets](docs/screenshots/02_sets.png)

### 2. Boolean Logic
Parses any expression with `~ & | ^ -> <->` (own recursive-descent parser, no `eval`), builds the **truth table**,
classifies it as tautology / contradiction / contingency, gives the DNF and CNF, and tests **logical equivalence**.

![Logic](docs/screenshots/03_logic.png)

### 3. Relations
Shows the relation matrix and checks reflexive, irreflexive, symmetric, antisymmetric, asymmetric and transitive.
Detects **equivalence relations** (with their classes) and **partial orders**, and computes the inverse and the
reflexive, symmetric and transitive closures (**Warshall's algorithm**).

![Relations](docs/screenshots/04_relations.png)

### 4. Graph Coloring
Draws the graph, lists the degrees, checks the **Handshaking lemma** (Σ deg(v) = 2|E|), colours it with the
**Welsh–Powell** algorithm and finds the exact **chromatic number χ(G)** by backtracking.

![Graph Coloring](docs/screenshots/05_graph_coloring.png)

### 5. Smart Exam Scheduler (all concepts together)

| Step | Concept | How it is used |
|------|---------|----------------|
| 1 | Sets | Each course is the set of its students |
| 2 | Relations | Courses X and Y conflict if X ∩ Y ≠ ∅ (symmetric, irreflexive) |
| 3 | Graph Coloring | Course = vertex, conflict = edge, colour = exam slot, χ(G) = minimum slots |
| 4 | Logic | The timetable is verified: ∀x,y : conflict(x,y) → slot(x) ≠ slot(y) |

Demo result: **6 courses fit in 3 exam slots instead of 6, with no student having two exams at the same time.**

![Exam Scheduler](docs/screenshots/06_exam_scheduler.png)

---

## Project structure

```
DiscreteLab/
├── app.py               # Graphical interface: local web server + API (Ahmed – leader)
├── web/index.html       # Interface design (HTML, CSS, JavaScript)
├── web/engine.js        # Same algorithms in JavaScript for the online / phone version
├── index.html           # Opens web/ on GitHub Pages
├── main.py              # Console version with a text menu
├── sets_module.py       # 1. Set Operations      (Mohanad)
├── logic_module.py      # 2. Boolean Logic       (Eslam)
├── relations_module.py  # 3. Relations           (Ibrahim)
├── graph_module.py      # 4. Graph Coloring      (Nour Eldin)
├── scheduler.py         # 5. Exam Scheduler      (Ahmed – leader)
├── utils.py             # Shared helpers: input parsing, formatting
├── run_windows.bat      # Double-click to start on Windows
├── run_mac_linux.sh     # Start on macOS / Linux
└── docs/screenshots/    # Screenshots used in this README
```

**How the interface works:** `app.py` starts a small web server on your own computer (`127.0.0.1`, nothing goes
to the internet). The page sends your input to Python, the team's modules compute the answer, and the page draws
the result (tables, Venn diagram, coloured graph, timetable). When there is no Python server (GitHub Pages, phone),
the page uses `web/engine.js`, which implements the same algorithms and gives the same results. The sidebar shows
which engine is running.

---

## Discrete Structures concepts used

- **Sets:** ∪, ∩, −, ⊕, complement, ×, power set, |A ∪ B| = |A| + |B| − |A ∩ B|, (A ∪ B)' = A' ∩ B'
- **Propositional logic:** connectives, truth tables (2ⁿ rows), tautology, equivalence, DNF / CNF
- **Relations:** properties, equivalence classes, partial orders, matrix representation, closures, Warshall
- **Graph theory:** degree, Handshaking lemma, adjacency matrix, proper coloring, χ(G), Welsh–Powell, backtracking

## References

1. Kenneth H. Rosen, *Discrete Mathematics and Its Applications*, McGraw-Hill.
2. D. J. A. Welsh and M. B. Powell, "An upper bound for the chromatic number of a graph and its application to
   timetabling problems", *The Computer Journal*, 1967.

## License

MIT – see [LICENSE](LICENSE).
