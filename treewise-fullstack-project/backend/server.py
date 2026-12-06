"""
TreeWise Backend API Server
Powered by Python HTTP Server + C Data Structure Engine.
Exposes RESTful endpoints for BST/AVL tree operations, rotation telemetry,
Huffman compression, Expression AST compiler IR, empirical benchmarks, and lab reports.
"""

import os
import sys
import json
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from tree_bridge import (
    TreeDS,
    CTreeEngine,
    build_huffman_compression,
    build_expression_ast,
    run_empirical_benchmark
)

PORT = 8000
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))

# Active session state
active_tree = TreeDS()
active_mode = "bst"  # "bst" or "avl"
rotation_history = []
inserted_order = [50, 30, 70, 20, 40, 60, 80]

for v in inserted_order:
    active_tree.insert_bst(v)

c_engine = CTreeEngine()


class TreeWiseAPIHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)

    def _send_json_response(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path

        if path == '/api/tree':
            self._send_json_response({
                "status": "success",
                "backend": f"Python {sys.version.split()[0]} + C Data Structure Engine",
                "mode": active_mode,
                "tree": active_tree.to_dict(),
                "metrics": active_tree.compute_metrics(),
                "rotations": rotation_history[-15:]
            })
            return

        elif path == '/api/traverse':
            query = parse_qs(url.query)
            t_type = query.get('type', ['inorder'])[0].lower()

            if t_type == 'inorder':
                steps = active_tree.inorder_steps()
            elif t_type == 'preorder':
                steps = active_tree.preorder_steps()
            elif t_type == 'postorder':
                steps = active_tree.postorder_steps()
            elif t_type == 'levelorder':
                steps = active_tree.levelorder_steps()
            else:
                self._send_json_response({"status": "error", "message": "Unknown traversal type"}, 400)
                return

            self._send_json_response({
                "status": "success",
                "algorithm": t_type,
                "total_steps": len(steps),
                "steps": steps
            })
            return

        elif path == '/api/search':
            query = parse_qs(url.query)
            val_param = query.get('val', [None])[0]
            if val_param is None:
                self._send_json_response({"status": "error", "message": "Missing 'val' query parameter"}, 400)
                return
            try:
                target = int(val_param)
            except ValueError:
                self._send_json_response({"status": "error", "message": "val must be an integer"}, 400)
                return

            result = active_tree.search_bst(target)
            self._send_json_response({
                "status": "success",
                "target": target,
                "found": result["found"],
                "path": result["path"],
                "comparisons": result["comparisons"]
            })
            return

        elif path == '/api/health':
            self._send_json_response({
                "status": "online",
                "platform": sys.platform,
                "python_version": sys.version.split()[0],
                "c_engine_active": c_engine.lib is not None,
                "struct_sizeof_bytes": TreeDS.STRUCT_SIZE_BYTES
            })
            return

        elif path == '/api/report':
            metrics = active_tree.compute_metrics()
            inorder_vals = [s["current"] for s in active_tree.inorder_steps()]
            md = [
                "# TreeWise Technical Lab Report",
                f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"**Engine Mode:** {active_mode.upper()} (`sizeof(TreeNode) = {metrics['struct_sizeof']} bytes`)",
                "",
                "## 1. Structural & Asymptotic Metrics",
                f"- **Total Nodes ($N$):** {metrics['node_count']}",
                f"- **Actual Height ($h$):** {metrics['height']}",
                f"- **Optimal Minimum Height ($\\lfloor \\log_2 N \\rfloor + 1$):** {metrics['optimal_height']}",
                f"- **Balance Efficiency:** {metrics['balance_efficiency_pct']}%",
                f"- **AVL Balanced Invariant ($|BF| \\le 1$):** {'PASS' if metrics['is_avl_balanced'] else 'FAIL (Skewed)'}",
                f"- **BST Ordering Invariant:** {'PASS' if metrics['is_valid_bst'] else 'FAIL'}",
                f"- **Allocated Heap Footprint:** {metrics['total_heap_bytes']} bytes",
                "",
                "## 2. Inorder Traversal (Sorted Verification)",
                f"`{inorder_vals}`",
                "",
                "## 3. Rotation Telemetry History",
            ]
            if rotation_history:
                for i, r in enumerate(rotation_history, 1):
                    md.append(f"{i}. **{r['type']}** at pivot `{r['pivot']}` — {r['reason']}")
            else:
                md.append("_No rotations triggered in current session._")

            self._send_json_response({
                "status": "success",
                "markdown": "\n".join(md),
                "metrics": metrics,
                "rotations": rotation_history
            })
            return

        super().do_GET()

    def do_POST(self):
        global active_tree, active_mode, rotation_history, inserted_order

        url = urlparse(self.path)
        path = url.path
        content_len = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_len).decode('utf-8')
        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._send_json_response({"status": "error", "message": "Invalid JSON body"}, 400)
            return

        if path == '/api/mode':
            new_mode = data.get('mode', 'bst').lower()
            if new_mode not in ('bst', 'avl'):
                self._send_json_response({"status": "error", "message": "Mode must be 'bst' or 'avl'"}, 400)
                return
            active_mode = new_mode
            # Rebuild current keys under new mode
            current_keys = list(inserted_order)
            active_tree = TreeDS()
            rotation_history = []
            for k in current_keys:
                if active_mode == 'avl':
                    active_tree, rots = active_tree.insert_avl(k)
                    rotation_history.extend(rots)
                else:
                    active_tree.insert_bst(k)
            self._send_json_response({
                "status": "success",
                "mode": active_mode,
                "tree": active_tree.to_dict(),
                "metrics": active_tree.compute_metrics(),
                "rotations": rotation_history
            })
            return

        elif path == '/api/insert':
            val = data.get('val')
            req_mode = data.get('mode', active_mode).lower()
            if req_mode in ('bst', 'avl'):
                active_mode = req_mode

            if val is None or not isinstance(val, int) or isinstance(val, bool):
                self._send_json_response({"status": "error", "message": "Field 'val' (int) required"}, 400)
                return

            if val not in inserted_order:
                inserted_order.append(val)

            rots = []
            if active_mode == 'avl':
                active_tree, rots = active_tree.insert_avl(val)
                rotation_history.extend(rots)
            else:
                active_tree.insert_bst(val)

            self._send_json_response({
                "status": "success",
                "mode": active_mode,
                "message": f"Inserted {val} via {active_mode.upper()} Engine",
                "rotations_triggered": rots,
                "tree": active_tree.to_dict(),
                "metrics": active_tree.compute_metrics()
            })
            return

        elif path == '/api/delete':
            val = data.get('val')
            req_mode = data.get('mode', active_mode).lower()
            if req_mode in ('bst', 'avl'):
                active_mode = req_mode

            if val is None or not isinstance(val, int) or isinstance(val, bool):
                self._send_json_response({"status": "error", "message": "Field 'val' (int) required"}, 400)
                return

            if val in inserted_order:
                inserted_order.remove(val)

            rots = []
            if active_mode == 'avl':
                active_tree, rots = active_tree.delete_avl(val)
                rotation_history.extend(rots)
            else:
                active_tree = active_tree.delete_bst(val)

            if active_tree is None:
                active_tree = TreeDS()

            self._send_json_response({
                "status": "success",
                "mode": active_mode,
                "message": f"Deleted {val} via {active_mode.upper()} Engine",
                "rotations_triggered": rots,
                "tree": active_tree.to_dict(),
                "metrics": active_tree.compute_metrics()
            })
            return

        elif path == '/api/preset':
            preset_name = data.get('preset', 'classic')
            req_mode = data.get('mode', active_mode).lower()
            if req_mode in ('bst', 'avl'):
                active_mode = req_mode

            presets = {
                "balanced": [50, 25, 75, 12, 37, 62, 87],
                "classic": [50, 30, 70, 20, 40, 60, 80],
                "dense": [40, 20, 60, 10, 30, 50, 70, 5, 15, 25, 35],
                "skewed": [10, 20, 30, 40, 50, 60, 70],
                "avl_lr_demo": [30, 10, 20, 50, 40]
            }
            vals = presets.get(preset_name, presets['classic'])
            inserted_order = list(vals)
            active_tree = TreeDS()
            rotation_history = []

            for v in vals:
                if active_mode == 'avl':
                    active_tree, rots = active_tree.insert_avl(v)
                    rotation_history.extend(rots)
                else:
                    active_tree.insert_bst(v)

            self._send_json_response({
                "status": "success",
                "mode": active_mode,
                "preset": preset_name,
                "values": vals,
                "rotations_triggered": rotation_history,
                "tree": active_tree.to_dict(),
                "metrics": active_tree.compute_metrics()
            })
            return

        elif path == '/api/clear':
            active_tree = TreeDS()
            inserted_order = []
            rotation_history = []
            self._send_json_response({
                "status": "success",
                "message": "Tree successfully cleared",
                "tree": None,
                "metrics": active_tree.compute_metrics()
            })
            return

        elif path == '/api/huffman':
            text = data.get('text', '')
            if not isinstance(text, str) or not text.strip():
                self._send_json_response({"status": "error", "message": "Non-empty 'text' string required"}, 400)
                return
            result = build_huffman_compression(text)
            if "error" in result:
                self._send_json_response({"status": "error", "message": result["error"]}, 400)
                return
            self._send_json_response({"status": "success", **result})
            return

        elif path == '/api/ast':
            expr = data.get('expr', '')
            if not isinstance(expr, str) or not expr.strip():
                self._send_json_response({"status": "error", "message": "Non-empty 'expr' string required"}, 400)
                return
            result = build_expression_ast(expr)
            if "error" in result:
                self._send_json_response({"status": "error", "message": result["error"]}, 400)
                return
            self._send_json_response({"status": "success", **result})
            return

        elif path == '/api/benchmark':
            sequential = bool(data.get('sequential', True))
            result = run_empirical_benchmark(sequential=sequential)
            self._send_json_response({"status": "success", **result})
            return

        self._send_json_response({"status": "error", "message": "Endpoint not found"}, 404)


def run_server(port=PORT):
    server = HTTPServer(('0.0.0.0', port), TreeWiseAPIHandler)
    print("=" * 64)
    print(f"🌲 TreeWise Full-Stack Platform Running")
    print(f"📡 API Endpoints:   http://localhost:{port}/api/tree | /api/huffman | /api/ast | /api/benchmark")
    print(f"🌐 Web Dashboard:   http://localhost:{port}/")
    print(f"⚙️  Architecture:    Python REST API + C Tree Engine")
    print("=" * 64)
    server.serve_forever()


if __name__ == '__main__':
    run_server()
