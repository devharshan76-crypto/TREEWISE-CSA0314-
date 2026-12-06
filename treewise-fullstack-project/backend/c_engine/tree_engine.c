#include "tree_engine.h"
#include <limits.h>

static int max_int(int a, int b) {
    return (a > b) ? a : b;
}

TreeNode* create_node(int val) {
    TreeNode *node = (TreeNode*)malloc(sizeof(TreeNode));
    if (!node) return NULL;
    node->val = val;
    node->height = 1;
    node->left = NULL;
    node->right = NULL;
    return node;
}

int get_height(TreeNode *node) {
    if (!node) return 0;
    return node->height;
}

int get_balance_factor(TreeNode *node) {
    if (!node) return 0;
    return get_height(node->left) - get_height(node->right);
}

static void update_height(TreeNode *node) {
    if (node) {
        node->height = 1 + max_int(get_height(node->left), get_height(node->right));
    }
}

TreeNode* bst_insert(TreeNode *root, int val) {
    if (!root) return create_node(val);
    if (val < root->val) {
        root->left = bst_insert(root->left, val);
    } else if (val > root->val) {
        root->right = bst_insert(root->right, val);
    }
    update_height(root);
    return root;
}

static TreeNode* min_value_node(TreeNode *node) {
    TreeNode *curr = node;
    while (curr && curr->left != NULL) {
        curr = curr->left;
    }
    return curr;
}

TreeNode* bst_delete(TreeNode *root, int val) {
    if (!root) return NULL;

    if (val < root->val) {
        root->left = bst_delete(root->left, val);
    } else if (val > root->val) {
        root->right = bst_delete(root->right, val);
    } else {
        if (!root->left) {
            TreeNode *temp = root->right;
            free(root);
            return temp;
        } else if (!root->right) {
            TreeNode *temp = root->left;
            free(root);
            return temp;
        }
        TreeNode *temp = min_value_node(root->right);
        root->val = temp->val;
        root->right = bst_delete(root->right, temp->val);
    }
    update_height(root);
    return root;
}

TreeNode* bst_search(TreeNode *root, int val) {
    if (!root || root->val == val) return root;
    if (val < root->val) return bst_search(root->left, val);
    return bst_search(root->right, val);
}

int bst_search_comparisons(TreeNode *root, int val) {
    int cmp = 0;
    TreeNode *curr = root;
    while (curr) {
        cmp++;
        if (curr->val == val) return cmp;
        curr = (val < curr->val) ? curr->left : curr->right;
    }
    return cmp;
}

void free_tree(TreeNode *root) {
    if (!root) return;
    free_tree(root->left);
    free_tree(root->right);
    free(root);
}

int get_node_count(TreeNode *root) {
    if (!root) return 0;
    return 1 + get_node_count(root->left) + get_node_count(root->right);
}

int get_leaf_count(TreeNode *root) {
    if (!root) return 0;
    if (!root->left && !root->right) return 1;
    return get_leaf_count(root->left) + get_leaf_count(root->right);
}

bool is_avl_balanced(TreeNode *root) {
    if (!root) return true;
    int bf = get_balance_factor(root);
    if (bf < -1 || bf > 1) return false;
    return is_avl_balanced(root->left) && is_avl_balanced(root->right);
}

static bool is_valid_bst_helper(TreeNode *root, long long min_val, long long max_val) {
    if (!root) return true;
    if (root->val <= min_val || root->val >= max_val) return false;
    return is_valid_bst_helper(root->left, min_val, root->val) &&
           is_valid_bst_helper(root->right, root->val, max_val);
}

bool is_valid_bst(TreeNode *root) {
    return is_valid_bst_helper(root, (long long)INT_MIN - 1, (long long)INT_MAX + 1);
}

TreeMetrics compute_metrics(TreeNode *root) {
    TreeMetrics m;
    m.node_count = get_node_count(root);
    m.height = get_height(root);
    m.leaf_count = get_leaf_count(root);
    m.internal_count = m.node_count - m.leaf_count;
    m.is_balanced = is_avl_balanced(root) ? 1 : 0;
    m.is_valid_bst = is_valid_bst(root) ? 1 : 0;
    return m;
}

/* --- Traversals --- */
static int inorder_helper(TreeNode *root, int *buffer, int *idx, int max_size) {
    if (!root || *idx >= max_size) return *idx;
    inorder_helper(root->left, buffer, idx, max_size);
    if (*idx < max_size) buffer[(*idx)++] = root->val;
    inorder_helper(root->right, buffer, idx, max_size);
    return *idx;
}

int traverse_inorder(TreeNode *root, int *buffer, int max_size) {
    int idx = 0;
    return inorder_helper(root, buffer, &idx, max_size);
}

static int preorder_helper(TreeNode *root, int *buffer, int *idx, int max_size) {
    if (!root || *idx >= max_size) return *idx;
    if (*idx < max_size) buffer[(*idx)++] = root->val;
    preorder_helper(root->left, buffer, idx, max_size);
    preorder_helper(root->right, buffer, idx, max_size);
    return *idx;
}

int traverse_preorder(TreeNode *root, int *buffer, int max_size) {
    int idx = 0;
    return preorder_helper(root, buffer, &idx, max_size);
}

static int postorder_helper(TreeNode *root, int *buffer, int *idx, int max_size) {
    if (!root || *idx >= max_size) return *idx;
    postorder_helper(root->left, buffer, idx, max_size);
    postorder_helper(root->right, buffer, idx, max_size);
    if (*idx < max_size) buffer[(*idx)++] = root->val;
    return *idx;
}

int traverse_postorder(TreeNode *root, int *buffer, int max_size) {
    int idx = 0;
    return postorder_helper(root, buffer, &idx, max_size);
}

int traverse_levelorder(TreeNode *root, int *buffer, int max_size) {
    if (!root || max_size <= 0) return 0;
    int cap = get_node_count(root) + 4;
    TreeNode **queue = (TreeNode**)malloc(sizeof(TreeNode*) * cap);
    if (!queue) return 0;
    int front = 0, rear = 0, idx = 0;

    queue[rear++] = root;
    while (front < rear && idx < max_size) {
        TreeNode *curr = queue[front++];
        buffer[idx++] = curr->val;
        if (curr->left && rear < cap) queue[rear++] = curr->left;
        if (curr->right && rear < cap) queue[rear++] = curr->right;
    }

    free(queue);
    return idx;
}

/* --- AVL Rotations, Insert & Delete --- */
TreeNode* right_rotate(TreeNode *y) {
    TreeNode *x = y->left;
    TreeNode *T2 = x->right;

    x->right = y;
    y->left = T2;

    update_height(y);
    update_height(x);
    return x;
}

TreeNode* left_rotate(TreeNode *x) {
    TreeNode *y = x->right;
    TreeNode *T2 = y->left;

    y->left = x;
    x->right = T2;

    update_height(x);
    update_height(y);
    return y;
}

TreeNode* avl_insert(TreeNode *node, int val) {
    if (!node) return create_node(val);

    if (val < node->val) {
        node->left = avl_insert(node->left, val);
    } else if (val > node->val) {
        node->right = avl_insert(node->right, val);
    } else {
        return node;
    }

    update_height(node);
    int balance = get_balance_factor(node);

    // LL
    if (balance > 1 && val < node->left->val)
        return right_rotate(node);
    // RR
    if (balance < -1 && val > node->right->val)
        return left_rotate(node);
    // LR
    if (balance > 1 && val > node->left->val) {
        node->left = left_rotate(node->left);
        return right_rotate(node);
    }
    // RL
    if (balance < -1 && val < node->right->val) {
        node->right = right_rotate(node->right);
        return left_rotate(node);
    }

    return node;
}

TreeNode* avl_delete(TreeNode *root, int val) {
    if (!root) return NULL;

    if (val < root->val) {
        root->left = avl_delete(root->left, val);
    } else if (val > root->val) {
        root->right = avl_delete(root->right, val);
    } else {
        if (!root->left || !root->right) {
            TreeNode *temp = root->left ? root->left : root->right;
            if (!temp) {
                free(root);
                return NULL;
            } else {
                *root = *temp;
                free(temp);
            }
        } else {
            TreeNode *temp = min_value_node(root->right);
            root->val = temp->val;
            root->right = avl_delete(root->right, temp->val);
        }
    }

    update_height(root);
    int balance = get_balance_factor(root);

    // LL
    if (balance > 1 && get_balance_factor(root->left) >= 0)
        return right_rotate(root);
    // LR
    if (balance > 1 && get_balance_factor(root->left) < 0) {
        root->left = left_rotate(root->left);
        return right_rotate(root);
    }
    // RR
    if (balance < -1 && get_balance_factor(root->right) <= 0)
        return left_rotate(root);
    // RL
    if (balance < -1 && get_balance_factor(root->right) > 0) {
        root->right = right_rotate(root->right);
        return left_rotate(root);
    }

    return root;
}

/* --- Huffman Min-Heap & Compression Tree --- */
static HuffmanNode* create_huff_node(unsigned char ch, int freq, int is_leaf, HuffmanNode *l, HuffmanNode *r) {
    HuffmanNode *n = (HuffmanNode*)malloc(sizeof(HuffmanNode));
    if (!n) return NULL;
    n->ch = ch;
    n->freq = freq;
    n->is_leaf = is_leaf;
    n->left = l;
    n->right = r;
    return n;
}

static void swap_huff(HuffmanNode **a, HuffmanNode **b) {
    HuffmanNode *t = *a;
    *a = *b;
    *b = t;
}

static void min_heapify(HuffmanNode **heap, int size, int idx) {
    int smallest = idx;
    int left = 2 * idx + 1;
    int right = 2 * idx + 2;
    if (left < size && heap[left]->freq < heap[smallest]->freq) smallest = left;
    if (right < size && heap[right]->freq < heap[smallest]->freq) smallest = right;
    if (smallest != idx) {
        swap_huff(&heap[idx], &heap[smallest]);
        min_heapify(heap, size, smallest);
    }
}

static HuffmanNode* extract_min(HuffmanNode **heap, int *size) {
    HuffmanNode *min_node = heap[0];
    heap[0] = heap[--(*size)];
    min_heapify(heap, *size, 0);
    return min_node;
}

static void insert_heap(HuffmanNode **heap, int *size, HuffmanNode *node) {
    int i = (*size)++;
    while (i > 0 && node->freq < heap[(i - 1) / 2]->freq) {
        heap[i] = heap[(i - 1) / 2];
        i = (i - 1) / 2;
    }
    heap[i] = node;
}

HuffmanNode* build_huffman_tree(const char *text, int len) {
    if (!text || len <= 0) return NULL;
    int freq[256] = {0};
    for (int i = 0; i < len; i++) {
        freq[(unsigned char)text[i]]++;
    }

    HuffmanNode *heap[256];
    int size = 0;
    for (int i = 0; i < 256; i++) {
        if (freq[i] > 0) {
            insert_heap(heap, &size, create_huff_node((unsigned char)i, freq[i], 1, NULL, NULL));
        }
    }

    if (size == 0) return NULL;
    if (size == 1) {
        HuffmanNode *only = extract_min(heap, &size);
        return create_huff_node(0, only->freq, 0, only, NULL);
    }

    while (size > 1) {
        HuffmanNode *left = extract_min(heap, &size);
        HuffmanNode *right = extract_min(heap, &size);
        HuffmanNode *merged = create_huff_node(0, left->freq + right->freq, 0, left, right);
        insert_heap(heap, &size, merged);
    }
    return extract_min(heap, &size);
}

void free_huffman_tree(HuffmanNode *root) {
    if (!root) return;
    free_huffman_tree(root->left);
    free_huffman_tree(root->right);
    free(root);
}

int compute_huffman_total_bits(HuffmanNode *root, int depth) {
    if (!root) return 0;
    if (root->is_leaf) return root->freq * (depth == 0 ? 1 : depth);
    return compute_huffman_total_bits(root->left, depth + 1) +
           compute_huffman_total_bits(root->right, depth + 1);
}

/* --- Empirical Benchmark --- */
static TreeNode* bst_insert_iter_count(TreeNode *root, int val, long long *cmp) {
    TreeNode *node = create_node(val);
    if (!root) return node;
    TreeNode *curr = root, *parent = NULL;
    while (curr) {
        parent = curr;
        (*cmp)++;
        if (val < curr->val) curr = curr->left;
        else if (val > curr->val) curr = curr->right;
        else { free(node); return root; }
    }
    if (val < parent->val) parent->left = node;
    else parent->right = node;
    return root;
}

BenchmarkResult run_benchmark_c(int n, int sequential) {
    BenchmarkResult res;
    res.n = n;
    res.bst_comparisons = 0;
    res.avl_comparisons = 0;

    int *keys = (int*)malloc(sizeof(int) * n);
    for (int i = 0; i < n; i++) {
        keys[i] = sequential ? (i + 1) : ((i * 2654435761u) % (unsigned int)(n * 10));
    }

    TreeNode *bst = NULL;
    clock_t t0 = clock();
    for (int i = 0; i < n; i++) {
        bst = bst_insert_iter_count(bst, keys[i], &res.bst_comparisons);
    }
    clock_t t1 = clock();
    res.bst_insert_ms = ((double)(t1 - t0) / CLOCKS_PER_SEC) * 1000.0;
    res.bst_height = sequential ? n : get_height(bst);

    TreeNode *avl = NULL;
    clock_t t2 = clock();
    for (int i = 0; i < n; i++) {
        avl = avl_insert(avl, keys[i]);
    }
    clock_t t3 = clock();
    res.avl_insert_ms = ((double)(t3 - t2) / CLOCKS_PER_SEC) * 1000.0;
    res.avl_height = get_height(avl);

    for (int i = 0; i < n; i++) {
        res.avl_comparisons += bst_search_comparisons(avl, keys[i]);
    }

    free_tree(bst);
    free_tree(avl);
    free(keys);
    return res;
}
