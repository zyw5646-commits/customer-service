def count_nodes(node):
    if node is None:
        return 0

    left_count = count_nodes(node.left)
    right_count = count_nodes(node.right)
    return 1 + left_count + right_count

# root 用图表第 3 页的代码创建
print(count_nodes(root))  # 6