# TreeWise — Full-Stack Systems & Tree Algorithms Platform

[![TreeWise C & Python CI](https://github.com/yourusername/treewise/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/treewise/actions/workflows/ci.yml)

TreeWise bridges foundational **C Data Structures**, a **Python REST API**, and an interactive **React/SVG Dashboard** to demonstrate how trees power real-world computer science systems—not just toy textbook diagrams.

---

## Key Technical & Real-World Modules

1. **BST vs. Self-Balancing AVL Engine + C Pointer Telemetry**
   - Toggle live between **Unbalanced BST** and **AVL Self-Balancing** modes.
   - Real-time **Rotation Telemetry (`LL`, `RR`, `LR`, `RL`)** logs every rebalance event and pivot node.
   - Click any node on the interactive draggable canvas to inspect its **C `struct TreeNode` layout** (`addr`, `sizeof(TreeNode) = 24 bytes`, `left*`, `right*`, `height`, `balance_factor`).
   - Asymptotic health metrics: **Height vs. Optimal $\lfloor\log_2 N\rfloor + 1$**, **Balance Efficiency %**, and **Heap Memory Footprint**.

2. **Huffman Lossless Data Compression Lab (Real-World Application)**
   - Converts arbitrary text or DNA sequences into frequency tables and builds an optimal **Huffman Prefix Tree** via Min-Heap.
   - Renders the binary tree with **`0` / `1` edge bit labels**, displays variable-length prefix codes, computes exact **ASCII (8-bit) vs. Huffman bit savings %**, and performs round-trip decode verification.

3. **Compiler Expression AST & Bytecode IR Generator (Real-World Application)**
   - Recursive-descent parser builds an **Abstract Syntax Tree (AST)** respecting operator precedence (`^`, `*`, `/`, `+`, `-`, parentheses).
   - Evaluates bottom-up and emits **Prefix**, **Postfix (RPN)**, **Three-Address Intermediate Code (`t1 = 12 + 8`)**, and **Stack VM Bytecode (`PUSH`, `ADD`, `MUL`)**.

4. **Empirical Asymptotic Complexity Lab (`O(n)` vs `O(log n)`)**
   - Benchmarks Unbalanced BST vs. AVL across `N = 50..750` under **Sequential (Worst-Case Skewed)** and **Random** workloads.
   - Plots interactive SVG graphs comparing **Tree Height Growth** and **Average Key Comparisons per Search**.

5. **Faculty Assessment Quiz & Exportable `.md` Lab Report**
   - 5 diagnostic conceptual questions with explanations and live scoring.
   - One-click **Download `.MD` Lab Report** summarizing tree metrics, rotation logs, benchmark data, and assessment score.

6. **Automated C & Python CI Pipeline**
   - `.github/workflows/ci.yml` compiles `tree_engine.c` with `gcc` and runs both C (`test_engine.c`) and Python (`test_backend.py`) unit tests on every push.

---

## Architecture

```text
treewise/
├── .github/workflows/ci.yml    # Automated C + Python test pipeline
├── backend/
│   ├── c_engine/
│   │   ├── tree_engine.h       # C TreeNode, TreeMetrics, HuffmanNode structs
│   │   ├── tree_engine.c       # BST, AVL insert/delete, Huffman Min-Heap, benchmarks
│   │   ├── test_engine.c       # C unit test assertions
│   │   └── Makefile            # Builds libtree_engine.so / tree_engine.dll
│   ├── tree_bridge.py          # Python ctypes bridge + algorithms + AST/Huffman/Benchmarks
│   ├── server.py               # Python REST API (/api/insert, /api/huffman, /api/ast, /api/benchmark, /api/report)
│   └── test_backend.py         # Python unittest suite
├── frontend/
│   └── index.html              # Mobile-responsive interactive dashboard
├── index.html                  # Root entry for zero-config GitHub Pages deployment
└── README.md
```

---

## Running Locally (VS Code / Terminal)

```bash
cd backend
python server.py
```
Then open **`http://localhost:8000`** (desktop or mobile via your PC's Wi-Fi IP).

### Running Tests
```bash
# Python backend tests
python backend/test_backend.py

# C unit tests (when gcc is installed)
cd backend/c_engine && make test
```

---

## Step-by-Step: Upload & Publish on GitHub

1. **Create a new repository** at [github.com/new](https://github.com/new) named `treewise`.
2. **Push your code**:
   ```bash
   git init
   git add .
   git commit -m "feat: TreeWise C/Python full-stack platform with AVL, Huffman, AST & Benchmarks"
   git branch -M main
   git remote add origin https://github.com/<your-username>/treewise.git
   git push -u origin main
   ```
3. **Publish Live Website (GitHub Pages)**:
   - Open your GitHub repo → **Settings** → **Pages**.
   - Under **Branch**, pick **`main`** and **`/(root)`**, then click **Save**.
   - Your live URL will appear at `https://<your-username>.github.io/treewise/`.
   - GitHub Actions will simultaneously run `ci.yml` under the **Actions** tab to verify your C and Python test suites!
