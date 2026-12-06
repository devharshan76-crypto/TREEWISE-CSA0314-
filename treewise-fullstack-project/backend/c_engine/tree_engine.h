#ifndef TREE_ENGINE_H
#define TREE_ENGINE_H

#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>
#include <time.h>

/**
 * Node structure for Binary Search Tree and AVL Tree in C.
 */
typedef struct TreeNode {
    int val;
    int height;
    struct TreeNode *left;
    struct TreeNode *right;
} TreeNode;

/**
 * Structural & asymptotic metrics returned by C engine.
 */
typedef struct TreeMetrics {
    int node_count;
    int height;
    int leaf_count;
    int internal_count;
    int is_balanced;
    int is_valid_bst;
} TreeMetrics;

/**
 * Huffman coding tree node for lossless data compression.
 */
typedef struct HuffmanNode {
    unsigned char ch;
    int freq;
    int is_leaf;
    struct HuffmanNode *left;
    struct HuffmanNode *right;
} HuffmanNode;

/**
 * Benchmark comparison metrics between Unbalanced BST and AVL.
 */
typedef struct BenchmarkResult {
    int n;
    int bst_height;
    int avl_height;
    double bst_insert_ms;
    double avl_insert_ms;
    long long bst_comparisons;
    long long avl_comparisons;
} BenchmarkResult;

/* Basic BST operations */
TreeNode* create_node(int val);
TreeNode* bst_insert(TreeNode *root, int val);
TreeNode* bst_delete(TreeNode *root, int val);
TreeNode* bst_search(TreeNode *root, int val);
int bst_search_comparisons(TreeNode *root, int val);
void free_tree(TreeNode *root);

/* Tree properties & validation */
int get_height(TreeNode *node);
int get_balance_factor(TreeNode *node);
int get_node_count(TreeNode *root);
int get_leaf_count(TreeNode *root);
bool is_avl_balanced(TreeNode *root);
bool is_valid_bst(TreeNode *root);
TreeMetrics compute_metrics(TreeNode *root);

/* Traversals (writes node values into output buffer, returns count) */
int traverse_inorder(TreeNode *root, int *buffer, int max_size);
int traverse_preorder(TreeNode *root, int *buffer, int max_size);
int traverse_postorder(TreeNode *root, int *buffer, int max_size);
int traverse_levelorder(TreeNode *root, int *buffer, int max_size);

/* AVL Rotations, Insert & Delete */
TreeNode* right_rotate(TreeNode *y);
TreeNode* left_rotate(TreeNode *x);
TreeNode* avl_insert(TreeNode *node, int val);
TreeNode* avl_delete(TreeNode *root, int val);

/* Huffman Compression Engine */
HuffmanNode* build_huffman_tree(const char *text, int len);
void free_huffman_tree(HuffmanNode *root);
int compute_huffman_total_bits(HuffmanNode *root, int depth);

/* Empirical Complexity Benchmark */
BenchmarkResult run_benchmark_c(int n, int sequential);

#endif // TREE_ENGINE_H
