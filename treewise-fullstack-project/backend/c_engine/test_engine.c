#include <assert.h>
#include "tree_engine.h"

static void test_bst_and_traversals(void) {
    TreeNode *root = NULL;
    int vals[] = {50, 30, 70, 20, 40, 60, 80};
    for (int i = 0; i < 7; i++) {
        root = bst_insert(root, vals[i]);
    }
    assert(get_node_count(root) == 7);
    assert(is_valid_bst(root));
    assert(is_avl_balanced(root));

    int buf[16];
    int n = traverse_inorder(root, buf, 16);
    assert(n == 7);
    int expected_in[] = {20, 30, 40, 50, 60, 70, 80};
    for (int i = 0; i < 7; i++) assert(buf[i] == expected_in[i]);

    root = bst_delete(root, 50);
    assert(get_node_count(root) == 6);
    assert(is_valid_bst(root));
    assert(bst_search(root, 50) == NULL);
    assert(bst_search(root, 60) != NULL);

    free_tree(root);
    printf("[PASS] BST insert/delete/search/inorder\n");
}

static void test_avl_rebalancing(void) {
    TreeNode *avl = NULL;
    // Sequential insert of 1..15 would create height 15 in BST, but <= 5 in AVL
    for (int i = 1; i <= 15; i++) {
        avl = avl_insert(avl, i);
        assert(is_avl_balanced(avl));
        assert(is_valid_bst(avl));
    }
    assert(get_height(avl) == 4);

    // Delete nodes and ensure AVL invariant holds
    for (int i = 1; i <= 7; i++) {
        avl = avl_delete(avl, i);
        assert(is_avl_balanced(avl));
        assert(is_valid_bst(avl));
    }
    assert(get_node_count(avl) == 8);
    free_tree(avl);
    printf("[PASS] AVL insert/delete/rebalance invariants\n");
}

static void test_huffman_compression(void) {
    const char *sample = "ABRACADABRA";
    HuffmanNode *huff = build_huffman_tree(sample, (int)strlen(sample));
    assert(huff != NULL);
    int huff_bits = compute_huffman_total_bits(huff, 0);
    int ascii_bits = (int)strlen(sample) * 8;
    assert(huff_bits < ascii_bits);
    free_huffman_tree(huff);
    printf("[PASS] Huffman compression (%d bits vs %d ASCII bits)\n", huff_bits, ascii_bits);
}

int main(void) {
    test_bst_and_traversals();
    test_avl_rebalancing();
    test_huffman_compression();
    printf("All C Engine tests passed!\n");
    return 0;
}
