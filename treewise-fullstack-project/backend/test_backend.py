import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tree_bridge import (
    TreeDS,
    build_huffman_compression,
    build_expression_ast,
    run_empirical_benchmark
)


class TestTreeWiseBackend(unittest.TestCase):

    def test_bst_operations_and_traversals(self):
        t = TreeDS()
        for v in [50, 30, 70, 20, 40, 60, 80]:
            t.insert_bst(v)

        inorder = [s["current"] for s in t.inorder_steps()]
        self.assertEqual(inorder, [20, 30, 40, 50, 60, 70, 80])

        res = t.search_bst(40)
        self.assertTrue(res["found"])
        self.assertEqual(res["path"], [50, 30, 40])

        t = t.delete_bst(50)
        inorder_after = [s["current"] for s in t.inorder_steps()]
        self.assertEqual(inorder_after, [20, 30, 40, 60, 70, 80])

    def test_avl_rotations_and_balance(self):
        # Sequential insert triggers RR rotations and keeps height logarithmic
        avl = TreeDS()
        all_rots = []
        for v in range(1, 16):
            avl, rots = avl.insert_avl(v)
            all_rots.extend(rots)

        self.assertGreater(len(all_rots), 0)
        metrics = avl.compute_metrics()
        self.assertTrue(metrics["is_avl_balanced"])
        self.assertTrue(metrics["is_valid_bst"])
        self.assertEqual(metrics["height"], 4)

        # LR double rotation case: 30, 10, 20
        lr_tree = TreeDS()
        lr_rots = []
        for v in [30, 10, 20]:
            lr_tree, rots = lr_tree.insert_avl(v)
            lr_rots.extend(rots)
        self.assertEqual(lr_tree.val, 20)
        self.assertTrue(any("LR" in r["type"] for r in lr_rots))

        # AVL deletion keeps balance invariant
        for v in [1, 2, 3, 4, 5]:
            avl, _ = avl.delete_avl(v)
        self.assertTrue(avl.compute_metrics()["is_avl_balanced"])

    def test_huffman_compression_roundtrip(self):
        text = "TREEWISE DATA STRUCTURES AND ALGORITHMS COMPRESSION ENGINE"
        res = build_huffman_compression(text)
        self.assertNotIn("error", res)
        self.assertTrue(res["decoded_verified"])
        self.assertLess(res["compressed_bits"], res["original_bits"])
        self.assertGreater(res["savings_pct"], 0)
        self.assertIsNotNone(res["tree"])

    def test_expression_ast_compiler(self):
        res = build_expression_ast("(12 + 8) * (5 - 2) / 3")
        self.assertNotIn("error", res)
        self.assertEqual(res["result"], 20)
        self.assertEqual(res["postfix"], "12 8 + 5 2 - * 3 /")
        self.assertGreater(len(res["three_address_code"]), 0)
        self.assertGreater(len(res["bytecode"]), 0)

    def test_empirical_benchmark(self):
        res = run_empirical_benchmark(sequential=True)
        rows = res["results"]
        self.assertEqual(len(rows), 5)
        last = rows[-1]
        # For sequential input, BST height == N whereas AVL height == O(log N)
        self.assertEqual(last["bst_height"], last["n"])
        self.assertLessEqual(last["avl_height"], 12)
        self.assertGreater(last["bst_avg_search_cmp"], last["avl_avg_search_cmp"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
