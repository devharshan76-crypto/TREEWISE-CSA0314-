"""
TreeWise C-Data Structure & Algorithms Engine Bridge.

Bridges compiled C shared libraries (libtree_engine.so / tree_engine.dll) via ctypes
with mirrored C-semantics algorithms for cross-platform execution, rotation telemetry,
Huffman lossless compression, Expression AST compiler parsing, and empirical benchmarks.
"""

import os
import sys
import math
import time
import heapq
import ctypes
import random

DIR = os.path.dirname(os.path.abspath(__file__))
C_ENGINE_DIR = os.path.join(DIR, 'c_engine')


class CTreeNode(ctypes.Structure):
    pass


CTreeNode._fields_ = [
    ('val', ctypes.c_int),
    ('height', ctypes.c_int),
    ('left', ctypes.POINTER(CTreeNode)),
    ('right', ctypes.POINTER(CTreeNode))
]


class CTreeEngine:
    def __init__(self):
        self.lib = None
        self._load_c_library()

    def _load_c_library(self):
        """Attempts to load compiled C shared library (.dll / .so)."""
        dll_names = ['tree_engine.dll', 'libtree_engine.so', 'tree_engine.so']
        for name in dll_names:
            p = os.path.join(C_ENGINE_DIR, name)
            if os.path.exists(p):
                try:
                    self.lib = ctypes.CDLL(p)
                    self._setup_c_signatures()
                    print(f"[C Engine] Loaded compiled native binary: {p}")
                    return
                except Exception as e:
                    print(f"[C Engine] Warning: Failed loading {p}: {e}")

    def _setup_c_signatures(self):
        self.lib.create_node.argtypes = [ctypes.c_int]
        self.lib.create_node.restype = ctypes.POINTER(CTreeNode)
        self.lib.bst_insert.argtypes = [ctypes.POINTER(CTreeNode), ctypes.c_int]
        self.lib.bst_insert.restype = ctypes.POINTER(CTreeNode)
        self.lib.bst_delete.argtypes = [ctypes.POINTER(CTreeNode), ctypes.c_int]
        self.lib.bst_delete.restype = ctypes.POINTER(CTreeNode)
        self.lib.bst_search.argtypes = [ctypes.POINTER(CTreeNode), ctypes.c_int]
        self.lib.bst_search.restype = ctypes.POINTER(CTreeNode)
        self.lib.free_tree.argtypes = [ctypes.POINTER(CTreeNode)]
        self.lib.free_tree.restype = None
        self.lib.get_height.argtypes = [ctypes.POINTER(CTreeNode)]
        self.lib.get_height.restype = ctypes.c_int
        self.lib.get_balance_factor.argtypes = [ctypes.POINTER(CTreeNode)]
        self.lib.get_balance_factor.restype = ctypes.c_int
        self.lib.get_node_count.argtypes = [ctypes.POINTER(CTreeNode)]
        self.lib.get_node_count.restype = ctypes.c_int
        self.lib.traverse_inorder.argtypes = [ctypes.POINTER(CTreeNode), ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self.lib.traverse_inorder.restype = ctypes.c_int
        self.lib.traverse_preorder.argtypes = [ctypes.POINTER(CTreeNode), ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self.lib.traverse_preorder.restype = ctypes.c_int
        self.lib.traverse_postorder.argtypes = [ctypes.POINTER(CTreeNode), ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self.lib.traverse_postorder.restype = ctypes.c_int
        self.lib.traverse_levelorder.argtypes = [ctypes.POINTER(CTreeNode), ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self.lib.traverse_levelorder.restype = ctypes.c_int
        self.lib.avl_insert.argtypes = [ctypes.POINTER(CTreeNode), ctypes.c_int]
        self.lib.avl_insert.restype = ctypes.POINTER(CTreeNode)
        self.lib.avl_delete.argtypes = [ctypes.POINTER(CTreeNode), ctypes.c_int]
        self.lib.avl_delete.restype = ctypes.POINTER(CTreeNode)


class TreeDS:
    """
    Tree Data Structure controller supporting both Unbalanced BST and Self-Balancing AVL modes,
    complete with C struct telemetry, rotation logs, and step-by-step traversal traces.
    """
    STRUCT_SIZE_BYTES = ctypes.sizeof(CTreeNode)  # Exact 64-bit C struct size (24 bytes)

    def __init__(self, val=None):
        self.val = val
        self.height = 1 if val is not None else 0
        self.left = None
        self.right = None

    @staticmethod
    def _h(node):
        return node.height if node and node.val is not None else 0

    def update_height(self):
        if self.val is None:
            self.height = 0
            return
        self.height = 1 + max(self._h(self.left), self._h(self.right))

    def get_balance_factor(self):
        if self.val is None:
            return 0
        return self._h(self.left) - self._h(self.right)

    # --- Standard BST Insert & Delete ---
    def insert_bst(self, val):
        if self.val is None:
            self.val = val
            self.height = 1
            return self
        if val < self.val:
            if self.left is None:
                self.left = TreeDS(val)
            else:
                self.left.insert_bst(val)
        elif val > self.val:
            if self.right is None:
                self.right = TreeDS(val)
            else:
                self.right.insert_bst(val)
        self.update_height()
        return self

    def delete_bst(self, val):
        if self.val is None:
            return None
        if val < self.val:
            if self.left:
                self.left = self.left.delete_bst(val)
        elif val > self.val:
            if self.right:
                self.right = self.right.delete_bst(val)
        else:
            if self.left is None:
                return self.right
            if self.right is None:
                return self.left
            successor = self.right
            while successor.left:
                successor = successor.left
            self.val = successor.val
            self.right = self.right.delete_bst(successor.val)
        self.update_height()
        return self

    # --- AVL Rotations, Insert & Delete with Rotation Telemetry ---
    @staticmethod
    def _right_rotate(y):
        x = y.left
        t2 = x.right
        x.right = y
        y.left = t2
        y.update_height()
        x.update_height()
        return x

    @staticmethod
    def _left_rotate(x):
        y = x.right
        t2 = y.left
        y.left = x
        x.right = t2
        x.update_height()
        y.update_height()
        return y

    def insert_avl(self, val, rotations=None):
        if rotations is None:
            rotations = []
        if self.val is None:
            self.val = val
            self.height = 1
            return self, rotations

        if val < self.val:
            if self.left is None:
                self.left = TreeDS(val)
            else:
                self.left, _ = self.left.insert_avl(val, rotations)
        elif val > self.val:
            if self.right is None:
                self.right = TreeDS(val)
            else:
                self.right, _ = self.right.insert_avl(val, rotations)
        else:
            return self, rotations

        self.update_height()
        bf = self.get_balance_factor()

        # LL Case
        if bf > 1 and val < self.left.val:
            rotations.append({
                "type": "LL (Right Rotate)",
                "pivot": self.val,
                "bf": bf,
                "reason": f"Node {self.val} became left-heavy (BF={bf}) after inserting {val}"
            })
            return self._right_rotate(self), rotations

        # RR Case
        if bf < -1 and val > self.right.val:
            rotations.append({
                "type": "RR (Left Rotate)",
                "pivot": self.val,
                "bf": bf,
                "reason": f"Node {self.val} became right-heavy (BF={bf}) after inserting {val}"
            })
            return self._left_rotate(self), rotations

        # LR Case
        if bf > 1 and val > self.left.val:
            rotations.append({
                "type": "LR (Left-Right Double Rotate)",
                "pivot": self.val,
                "bf": bf,
                "reason": f"Left-Right zig-zag imbalance at node {self.val} (BF={bf})"
            })
            self.left = self._left_rotate(self.left)
            return self._right_rotate(self), rotations

        # RL Case
        if bf < -1 and val < self.right.val:
            rotations.append({
                "type": "RL (Right-Left Double Rotate)",
                "pivot": self.val,
                "bf": bf,
                "reason": f"Right-Left zig-zag imbalance at node {self.val} (BF={bf})"
            })
            self.right = self._right_rotate(self.right)
            return self._left_rotate(self), rotations

        return self, rotations

    def delete_avl(self, val, rotations=None):
        if rotations is None:
            rotations = []
        if self.val is None:
            return None, rotations

        if val < self.val:
            if self.left:
                self.left, _ = self.left.delete_avl(val, rotations)
        elif val > self.val:
            if self.right:
                self.right, _ = self.right.delete_avl(val, rotations)
        else:
            if self.left is None:
                return self.right, rotations
            if self.right is None:
                return self.left, rotations
            successor = self.right
            while successor.left:
                successor = successor.left
            self.val = successor.val
            self.right, _ = self.right.delete_avl(successor.val, rotations)

        self.update_height()
        bf = self.get_balance_factor()

        if bf > 1 and self.left and self.left.get_balance_factor() >= 0:
            rotations.append({"type": "LL (Right Rotate)", "pivot": self.val, "bf": bf, "reason": f"Rebalanced node {self.val} after deleting {val}"})
            return self._right_rotate(self), rotations

        if bf > 1 and self.left and self.left.get_balance_factor() < 0:
            rotations.append({"type": "LR (Double Rotate)", "pivot": self.val, "bf": bf, "reason": f"Rebalanced LR zig-zag at {self.val} after deleting {val}"})
            self.left = self._left_rotate(self.left)
            return self._right_rotate(self), rotations

        if bf < -1 and self.right and self.right.get_balance_factor() <= 0:
            rotations.append({"type": "RR (Left Rotate)", "pivot": self.val, "bf": bf, "reason": f"Rebalanced node {self.val} after deleting {val}"})
            return self._left_rotate(self), rotations

        if bf < -1 and self.right and self.right.get_balance_factor() > 0:
            rotations.append({"type": "RL (Double Rotate)", "pivot": self.val, "bf": bf, "reason": f"Rebalanced RL zig-zag at {self.val} after deleting {val}"})
            self.right = self._right_rotate(self.right)
            return self._left_rotate(self), rotations

        return self, rotations

    def search_bst(self, val):
        path = []
        comparisons = 0
        curr = self
        while curr and curr.val is not None:
            comparisons += 1
            path.append(curr.val)
            if curr.val == val:
                return {"found": True, "path": path, "comparisons": comparisons}
            elif val < curr.val:
                curr = curr.left
            else:
                curr = curr.right
        return {"found": False, "path": path, "comparisons": comparisons}

    def compute_metrics(self):
        if self.val is None:
            return {
                "node_count": 0,
                "height": 0,
                "optimal_height": 0,
                "leaf_count": 0,
                "internal_count": 0,
                "is_avl_balanced": True,
                "is_valid_bst": True,
                "balance_efficiency_pct": 100,
                "total_heap_bytes": 0,
                "struct_sizeof": self.STRUCT_SIZE_BYTES
            }

        nodes = []
        leaves = [0]
        balanced = [True]

        def walk(node, min_v, max_v):
            if not node or node.val is None:
                return True
            nodes.append(node)
            if not node.left and not node.right:
                leaves[0] += 1
            if abs(node.get_balance_factor()) > 1:
                balanced[0] = False
            if node.val <= min_v or node.val >= max_v:
                return False
            return walk(node.left, min_v, node.val) and walk(node.right, node.val, max_v)

        valid_bst = walk(self, float('-inf'), float('inf'))
        n = len(nodes)
        h = self.height
        opt_h = math.floor(math.log2(n)) + 1 if n > 0 else 0
        eff = round((opt_h / h) * 100, 1) if h > 0 else 100

        return {
            "node_count": n,
            "height": h,
            "optimal_height": opt_h,
            "leaf_count": leaves[0],
            "internal_count": n - leaves[0],
            "is_avl_balanced": balanced[0],
            "is_valid_bst": valid_bst,
            "balance_efficiency_pct": min(100.0, eff),
            "total_heap_bytes": n * self.STRUCT_SIZE_BYTES,
            "struct_sizeof": self.STRUCT_SIZE_BYTES
        }

    def to_dict(self):
        if self.val is None:
            return None
        return {
            "val": self.val,
            "height": self.height,
            "balance": self.get_balance_factor(),
            "addr": hex(id(self)),
            "left_addr": hex(id(self.left)) if self.left else "NULL",
            "right_addr": hex(id(self.right)) if self.right else "NULL",
            "sizeof": self.STRUCT_SIZE_BYTES,
            "left": self.left.to_dict() if self.left else None,
            "right": self.right.to_dict() if self.right else None
        }

    # --- Traversals with Recursion Depth & Call-Stack Trace ---
    def inorder_steps(self):
        steps, visited = [], []
        def helper(node, depth):
            if not node or node.val is None:
                return
            helper(node.left, depth + 1)
            visited.append(node.val)
            steps.append({
                "action": "visit",
                "current": node.val,
                "depth": depth,
                "visited": list(visited),
                "msg": f"[Stack Depth {depth}] Inorder visits {node.val} (Left -> Root -> Right)"
            })
            helper(node.right, depth + 1)
        helper(self, 1)
        return steps

    def preorder_steps(self):
        steps, visited = [], []
        def helper(node, depth):
            if not node or node.val is None:
                return
            visited.append(node.val)
            steps.append({
                "action": "visit",
                "current": node.val,
                "depth": depth,
                "visited": list(visited),
                "msg": f"[Stack Depth {depth}] Preorder visits root {node.val} first"
            })
            helper(node.left, depth + 1)
            helper(node.right, depth + 1)
        helper(self, 1)
        return steps

    def postorder_steps(self):
        steps, visited = [], []
        def helper(node, depth):
            if not node or node.val is None:
                return
            helper(node.left, depth + 1)
            helper(node.right, depth + 1)
            visited.append(node.val)
            steps.append({
                "action": "visit",
                "current": node.val,
                "depth": depth,
                "visited": list(visited),
                "msg": f"[Stack Depth {depth}] Postorder visits {node.val} after both subtrees"
            })
        helper(self, 1)
        return steps

    def levelorder_steps(self):
        steps, visited = [], []
        if self.val is None:
            return steps
        queue = [(self, 1)]
        steps.append({
            "action": "queue",
            "current": None,
            "depth": 1,
            "queue": [self.val],
            "visited": [],
            "msg": f"[Queue] Enqueued root {self.val}"
        })
        while queue:
            curr, lvl = queue.pop(0)
            visited.append(curr.val)
            if curr.left: queue.append((curr.left, lvl + 1))
            if curr.right: queue.append((curr.right, lvl + 1))
            steps.append({
                "action": "visit",
                "current": curr.val,
                "depth": lvl,
                "queue": [n.val for n, _ in queue],
                "visited": list(visited),
                "msg": f"[Level {lvl}] Dequeued and visited node {curr.val}"
            })
        return steps


# ==============================================================================
# REAL-WORLD APPLICATION 1: HUFFMAN LOSSLESS DATA COMPRESSION ENGINE
# ==============================================================================
class _HuffNode:
    def __init__(self, ch, freq, left=None, right=None):
        self.ch = ch
        self.freq = freq
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq


def build_huffman_compression(text: str):
    """
    Constructs a Huffman prefix binary tree using a Min-Heap priority queue,
    encodes the input text into variable-length bits, and validates decoding.
    """
    if not text:
        return {"error": "Input text cannot be empty."}

    freq_map = {}
    for ch in text:
        freq_map[ch] = freq_map.get(ch, 0) + 1

    heap = [_HuffNode(ch, f) for ch, f in freq_map.items()]
    heapq.heapify(heap)

    if len(heap) == 1:
        only = heapq.heappop(heap)
        root = _HuffNode(None, only.freq, left=only)
    else:
        while len(heap) > 1:
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)
            merged = _HuffNode(None, left.freq + right.freq, left, right)
            heapq.heappush(heap, merged)
        root = heap[0]

    codes = {}
    def gen_codes(node, prefix):
        if not node:
            return
        if node.ch is not None:
            codes[node.ch] = prefix if prefix else "0"
            return
        gen_codes(node.left, prefix + "0")
        gen_codes(node.right, prefix + "1")

    gen_codes(root, "")

    encoded_bits = "".join(codes[ch] for ch in text)

    # Decode verification
    decoded = []
    curr = root
    for bit in encoded_bits:
        curr = curr.left if bit == "0" else curr.right
        if curr.ch is not None:
            decoded.append(curr.ch)
            curr = root
    decoded_str = "".join(decoded)

    original_bits = len(text) * 8
    compressed_bits = len(encoded_bits)
    savings_pct = round((1 - (compressed_bits / original_bits)) * 100, 2) if original_bits > 0 else 0
    avg_bits_per_char = round(compressed_bits / len(text), 2)

    def serialize(node):
        if not node:
            return None
        display_ch = repr(node.ch)[1:-1] if node.ch is not None else None
        if node.ch == " ":
            display_ch = "SPC"
        label = f"'{display_ch}':{node.freq}" if node.ch is not None else f"Σ={node.freq}"
        return {
            "val": label,
            "is_leaf": node.ch is not None,
            "freq": node.freq,
            "ch": display_ch,
            "code": codes.get(node.ch) if node.ch is not None else None,
            "left": serialize(node.left),
            "right": serialize(node.right)
        }

    table = sorted([
        {
            "char": "SPACE" if ch == " " else ch,
            "freq": freq_map[ch],
            "code": codes[ch],
            "bits_len": len(codes[ch])
        }
        for ch in freq_map
    ], key=lambda x: (-x["freq"], x["bits_len"]))

    return {
        "text_length": len(text),
        "unique_chars": len(freq_map),
        "original_bits": original_bits,
        "compressed_bits": compressed_bits,
        "savings_pct": savings_pct,
        "avg_bits_per_char": avg_bits_per_char,
        "encoded_preview": encoded_bits[:240] + ("..." if len(encoded_bits) > 240 else ""),
        "decoded_verified": decoded_str == text,
        "table": table,
        "tree": serialize(root)
    }


# ==============================================================================
# REAL-WORLD APPLICATION 2: COMPILER EXPRESSION AST PARSER & IR GENERATOR
# ==============================================================================
def build_expression_ast(expr: str):
    """
    Tokenizes and parses an arithmetic expression into an Abstract Syntax Tree (AST),
    evaluates it bottom-up, and emits Infix/Prefix/Postfix + Stack-Machine IR bytecode.
    """
    tokens = []
    i = 0
    s = expr.replace(" ", "")
    if not s:
        return {"error": "Expression is empty."}

    while i < len(s):
        if s[i].isdigit() or s[i] == '.':
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                j += 1
            tokens.append(s[i:j])
            i = j
        elif s[i] in "+-*/^()":
            tokens.append(s[i])
            i += 1
        else:
            return {"error": f"Unsupported character '{s[i]}' in expression."}

    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else None

    def consume():
        tok = tokens[pos[0]]
        pos[0] += 1
        return tok

    def parse_expr():
        node = parse_term()
        while peek() in ('+', '-'):
            op = consume()
            right = parse_term()
            node = {"val": op, "type": "op", "left": node, "right": right}
        return node

    def parse_term():
        node = parse_power()
        while peek() in ('*', '/'):
            op = consume()
            right = parse_power()
            node = {"val": op, "type": "op", "left": node, "right": right}
        return node

    def parse_power():
        node = parse_factor()
        if peek() == '^':
            op = consume()
            right = parse_power()
            node = {"val": op, "type": "op", "left": node, "right": right}
        return node

    def parse_factor():
        tok = peek()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if tok == '(':
            consume()
            node = parse_expr()
            if peek() != ')':
                raise ValueError("Missing closing parenthesis ')'")
            consume()
            return node
        if tok in ('+', '-'):
            consume()
            sub = parse_factor()
            return {"val": tok, "type": "op", "left": {"val": "0", "type": "num", "left": None, "right": None}, "right": sub}
        try:
            float(tok)
            consume()
            return {"val": tok, "type": "num", "left": None, "right": None}
        except ValueError:
            raise ValueError(f"Unexpected token '{tok}'")

    try:
        ast = parse_expr()
        if pos[0] < len(tokens):
            raise ValueError(f"Unexpected trailing token '{tokens[pos[0]]}'")
    except ValueError as e:
        return {"error": str(e)}

    # Evaluate AST & Generate Traversals + Compiler IR Bytecode
    postfix, prefix, bytecode = [], [], []
    temp_counter = [1]
    ir_3ac = []

    def eval_ast(node):
        if node["type"] == "num":
            val = float(node["val"])
            prefix.append(node["val"])
            postfix.append(node["val"])
            bytecode.append(f"PUSH {node['val']}")
            return val, node["val"]

        prefix.append(node["val"])
        lv, l_name = eval_ast(node["left"])
        rv, r_name = eval_ast(node["right"])
        postfix.append(node["val"])

        op = node["val"]
        op_map = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '^': 'POW'}
        bytecode.append(op_map[op])

        t_var = f"t{temp_counter[0]}"
        temp_counter[0] += 1
        ir_3ac.append(f"{t_var} = {l_name} {op} {r_name}")

        if op == '+': res = lv + rv
        elif op == '-': res = lv - rv
        elif op == '*': res = lv * rv
        elif op == '/':
            if rv == 0:
                raise ZeroDivisionError("Division by zero in expression")
            res = lv / rv
        elif op == '^': res = lv ** rv
        return res, t_var

    try:
        result, _ = eval_ast(ast)
        if abs(result - round(result)) < 1e-9:
            result = int(round(result))
        else:
            result = round(result, 4)
    except Exception as e:
        return {"error": str(e)}

    return {
        "expression": expr,
        "result": result,
        "prefix": " ".join(prefix),
        "postfix": " ".join(postfix),
        "bytecode": bytecode,
        "three_address_code": ir_3ac,
        "tree": ast
    }


# ==============================================================================
# EMPIRICAL ASYMPTOTIC COMPLEXITY BENCHMARK (BST vs AVL)
# ==============================================================================
class _FastNode:
    __slots__ = ('val', 'height', 'left', 'right')
    def __init__(self, val):
        self.val = val
        self.height = 1
        self.left = None
        self.right = None


def run_empirical_benchmark(sequential=True):
    """
    Measures real CPU execution time (ms), resulting height, and average search comparisons
    for Unbalanced BST vs Self-Balancing AVL across increasing N.
    Uses iterative BST to safely demonstrate O(n) skew without hitting Python recursion limits.
    """
    sizes = [50, 150, 300, 500, 750]
    results = []

    for n in sizes:
        if sequential:
            keys = list(range(1, n + 1))
        else:
            rng = random.Random(42 + n)
            keys = list(range(1, n + 1))
            rng.shuffle(keys)

        # 1. Iterative Unbalanced BST
        bst_root = None
        bst_cmp = 0
        t0 = time.perf_counter()
        max_depth_seen = 0
        for k in keys:
            new_n = _FastNode(k)
            if bst_root is None:
                bst_root = new_n
                max_depth_seen = 1
                continue
            curr = bst_root
            depth = 1
            while True:
                bst_cmp += 1
                depth += 1
                if k < curr.val:
                    if curr.left is None:
                        curr.left = new_n
                        break
                    curr = curr.left
                elif k > curr.val:
                    if curr.right is None:
                        curr.right = new_n
                        break
                    curr = curr.right
                else:
                    break
            if depth > max_depth_seen:
                max_depth_seen = depth
        bst_ms = round((time.perf_counter() - t0) * 1000, 3)

        # Search comparisons on BST
        bst_search_cmp = 0
        for k in keys:
            curr = bst_root
            while curr:
                bst_search_cmp += 1
                if curr.val == k:
                    break
                curr = curr.left if k < curr.val else curr.right

        # 2. AVL Tree
        sys.setrecursionlimit(max(2000, sys.getrecursionlimit()))
        avl_root = TreeDS()
        t2 = time.perf_counter()
        for k in keys:
            avl_root, _ = avl_root.insert_avl(k)
        avl_ms = round((time.perf_counter() - t2) * 1000, 3)

        avl_search_cmp = 0
        for k in keys:
            avl_search_cmp += avl_root.search_bst(k)["comparisons"]

        results.append({
            "n": n,
            "bst_height": max_depth_seen,
            "avl_height": avl_root.height,
            "theoretical_log2": round(math.log2(n) + 1, 1),
            "bst_insert_ms": bst_ms,
            "avl_insert_ms": avl_ms,
            "bst_avg_search_cmp": round(bst_search_cmp / n, 1),
            "avl_avg_search_cmp": round(avl_search_cmp / n, 1),
        })

    return {
        "workload": "Sequential (Sorted Worst-Case)" if sequential else "Random Uniform Keys",
        "results": results
    }
