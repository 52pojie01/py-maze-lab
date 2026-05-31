#!/usr/bin/env python3
"""
py-maze-lab: 终端迷宫生成器与寻路算法可视化工具

在终端中生成迷宫，并可视化展示不同寻路算法的工作过程。
支持多种迷宫生成算法和寻路算法的对比。

纯 Python 实现，无外部依赖。
"""

import argparse
import heapq
import os
import random
import sys
import time
from collections import deque
from typing import Dict, List, Optional, Set, Tuple

# ============================================================
# ANSI 颜色定义
# ============================================================

class Colors:
    """ANSI 终端颜色代码"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"

    @staticmethod
    def supports_color() -> bool:
        if os.environ.get("NO_COLOR"):
            return False
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


USE_COLOR = Colors.supports_color()


def c(color: str, text: str) -> str:
    if USE_COLOR:
        return f"{color}{text}{Colors.RESET}"
    return text


# ============================================================
# 迷宫数据结构
# ============================================================

NORTH = (-1, 0, "N", "S")
SOUTH = (1, 0, "S", "N")
EAST = (0, 1, "E", "W")
WEST = (0, -1, "W", "E")
DIRECTIONS = [NORTH, SOUTH, EAST, WEST]


class Maze:
    """迷宫类：存储格子和墙壁信息"""

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.walls: Dict[Tuple[int, int], Set[str]] = {}
        for r in range(rows):
            for cc in range(cols):
                self.walls[(r, cc)] = {"N", "S", "E", "W"}

    def remove_wall(self, cell1: Tuple[int, int], cell2: Tuple[int, int]):
        r1, c1 = cell1
        r2, c2 = cell2
        if r1 == r2:
            if c1 < c2:
                self.walls[cell1].discard("E")
                self.walls[cell2].discard("W")
            else:
                self.walls[cell1].discard("W")
                self.walls[cell2].discard("E")
        elif c1 == c2:
            if r1 < r2:
                self.walls[cell1].discard("S")
                self.walls[cell2].discard("N")
            else:
                self.walls[cell1].discard("N")
                self.walls[cell2].discard("S")

    def get_neighbors(self, cell: Tuple[int, int]) -> List[Tuple[int, int]]:
        r, c = cell
        neighbors = []
        for dr, dc, direction, _ in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if direction not in self.walls[cell]:
                    neighbors.append((nr, nc))
        return neighbors

    def get_all_neighbors(self, cell: Tuple[int, int]) -> List[Tuple[int, int]]:
        r, c = cell
        neighbors = []
        for dr, dc, _, _ in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                neighbors.append((nr, nc))
        return neighbors


# ============================================================
# 迷宫生成算法
# ============================================================

def generate_recursive_backtracker(rows: int, cols: int, seed: Optional[int] = None) -> Maze:
    """递归回溯法（DFS）生成迷宫。特点：长走廊，路径曲折"""
    if seed is not None:
        random.seed(seed)
    maze = Maze(rows, cols)
    start = (0, 0)
    visited = {start}
    stack = [start]
    while stack:
        current = stack[-1]
        unvisited = [nb for nb in maze.get_all_neighbors(current) if nb not in visited]
        if unvisited:
            next_cell = random.choice(unvisited)
            maze.remove_wall(current, next_cell)
            visited.add(next_cell)
            stack.append(next_cell)
        else:
            stack.pop()
    return maze


def generate_prim(rows: int, cols: int, seed: Optional[int] = None) -> Maze:
    """Prim 算法生成迷宫。特点：分支多，短路径多"""
    if seed is not None:
        random.seed(seed)
    maze = Maze(rows, cols)
    start = (0, 0)
    visited = {start}
    frontier = [(start, nb) for nb in maze.get_all_neighbors(start)]
    while frontier:
        idx = random.randint(0, len(frontier) - 1)
        cell, neighbor = frontier.pop(idx)
        if neighbor not in visited:
            maze.remove_wall(cell, neighbor)
            visited.add(neighbor)
            for nb in maze.get_all_neighbors(neighbor):
                if nb not in visited:
                    frontier.append((neighbor, nb))
    return maze


def generate_kruskal(rows: int, cols: int, seed: Optional[int] = None) -> Maze:
    """Kruskal 算法生成迷宫。特点：各区域风格一致"""
    if seed is not None:
        random.seed(seed)
    maze = Maze(rows, cols)
    parent = {}
    rank = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx == ry:
            return False
        if rank[rx] < rank[ry]:
            rx, ry = ry, rx
        parent[ry] = rx
        if rank[rx] == rank[ry]:
            rank[rx] += 1
        return True

    for r in range(rows):
        for cc in range(cols):
            cell = (r, cc)
            parent[cell] = cell
            rank[cell] = 0

    edges = []
    for r in range(rows):
        for cc in range(cols):
            if cc + 1 < cols:
                edges.append(((r, cc), (r, cc + 1)))
            if r + 1 < rows:
                edges.append(((r, cc), (r + 1, cc)))
    random.shuffle(edges)

    for cell1, cell2 in edges:
        if union(cell1, cell2):
            maze.remove_wall(cell1, cell2)
    return maze


def generate_eller(rows: int, cols: int, seed: Optional[int] = None) -> Maze:
    """Eller 算法生成迷宫。特点：逐行生成，内存效率高"""
    if seed is not None:
        random.seed(seed)
    maze = Maze(rows, cols)
    sets = list(range(cols))
    next_set_id = cols

    for row in range(rows):
        is_last_row = (row == rows - 1)
        for col in range(cols - 1):
            if sets[col] != sets[col + 1]:
                if is_last_row or random.random() < 0.5:
                    old_set = sets[col + 1]
                    new_set = sets[col]
                    for i in range(cols):
                        if sets[i] == old_set:
                            sets[i] = new_set
                    maze.remove_wall((row, col), (row, col + 1))
        if is_last_row:
            break

        set_members: Dict[int, List[int]] = {}
        for col in range(cols):
            s = sets[col]
            set_members.setdefault(s, []).append(col)

        new_sets = [-1] * cols
        for s, members in set_members.items():
            down_cols = random.sample(members, random.randint(1, len(members)))
            for col in down_cols:
                maze.remove_wall((row, col), (row + 1, col))
                new_sets[col] = s
            for col in members:
                if col not in down_cols:
                    new_sets[col] = next_set_id
                    next_set_id += 1

        for col in range(cols):
            if new_sets[col] == -1:
                new_sets[col] = next_set_id
                next_set_id += 1
        sets = new_sets

    return maze


# ============================================================
# 寻路算法
# ============================================================

class PathResult:
    def __init__(self):
        self.path: List[Tuple[int, int]] = []
        self.explored: List[Tuple[int, int]] = []
        self.found: bool = False
        self.nodes_explored: int = 0
        self.path_length: int = 0
        self.time_ms: float = 0.0


def _reconstruct_path(came_from: dict, start: Tuple[int, int], goal: Tuple[int, int]) -> List[Tuple[int, int]]:
    """从 came_from 字典重建路径"""
    path = []
    node = goal
    while node != start:
        path.append(node)
        node = came_from[node]
    path.append(start)
    path.reverse()
    return path


def find_astar(maze: Maze, start: Tuple[int, int], goal: Tuple[int, int]) -> PathResult:
    """A* 寻路算法。使用曼哈顿距离启发，保证最短路径"""
    result = PathResult()
    t0 = time.perf_counter()

    def h(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    counter = 0
    open_set = [(h(start, goal), counter, start)]
    came_from = {}
    g_score = {start: 0}
    closed: Set[Tuple[int, int]] = set()

    while open_set:
        _, _, current = heapq.heappop(open_set)
        if current in closed:
            continue
        closed.add(current)
        result.explored.append(current)

        if current == goal:
            result.found = True
            break

        for neighbor in maze.get_neighbors(current):
            if neighbor in closed:
                continue
            tentative_g = g_score[current] + 1
            if tentative_g < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                counter += 1
                heapq.heappush(open_set, (tentative_g + h(neighbor, goal), counter, neighbor))

    if result.found:
        result.path = _reconstruct_path(came_from, start, goal)
    result.nodes_explored = len(result.explored)
    result.path_length = len(result.path)
    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def find_dijkstra(maze: Maze, start: Tuple[int, int], goal: Tuple[int, int]) -> PathResult:
    """Dijkstra 算法。无启发函数，保证最短路径"""
    result = PathResult()
    t0 = time.perf_counter()

    counter = 0
    open_set = [(0, counter, start)]
    came_from = {}
    dist = {start: 0}
    closed: Set[Tuple[int, int]] = set()

    while open_set:
        d, _, current = heapq.heappop(open_set)
        if current in closed:
            continue
        closed.add(current)
        result.explored.append(current)

        if current == goal:
            result.found = True
            break

        for neighbor in maze.get_neighbors(current):
            if neighbor in closed:
                continue
            new_dist = d + 1
            if new_dist < dist.get(neighbor, float('inf')):
                came_from[neighbor] = current
                dist[neighbor] = new_dist
                counter += 1
                heapq.heappush(open_set, (new_dist, counter, neighbor))

    if result.found:
        result.path = _reconstruct_path(came_from, start, goal)
    result.nodes_explored = len(result.explored)
    result.path_length = len(result.path)
    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def find_bfs(maze: Maze, start: Tuple[int, int], goal: Tuple[int, int]) -> PathResult:
    """广度优先搜索。无权图中最短路径"""
    result = PathResult()
    t0 = time.perf_counter()

    queue = deque([start])
    came_from = {start: None}
    visited = {start}

    while queue:
        current = queue.popleft()
        result.explored.append(current)
        if current == goal:
            result.found = True
            break
        for neighbor in maze.get_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                queue.append(neighbor)

    if result.found:
        result.path = _reconstruct_path(came_from, start, goal)
    result.nodes_explored = len(result.explored)
    result.path_length = len(result.path)
    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def find_dfs(maze: Maze, start: Tuple[int, int], goal: Tuple[int, int]) -> PathResult:
    """深度优先搜索。不保证最短路径"""
    result = PathResult()
    t0 = time.perf_counter()

    stack = [start]
    came_from = {start: None}
    visited = {start}

    while stack:
        current = stack.pop()
        result.explored.append(current)
        if current == goal:
            result.found = True
            break
        neighbors = maze.get_neighbors(current)
        random.shuffle(neighbors)
        for neighbor in neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                stack.append(neighbor)

    if result.found:
        result.path = _reconstruct_path(came_from, start, goal)
    result.nodes_explored = len(result.explored)
    result.path_length = len(result.path)
    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def find_greedy(maze: Maze, start: Tuple[int, int], goal: Tuple[int, int]) -> PathResult:
    """贪心最佳优先搜索。只用启发函数，通常很快但不保证最短"""
    result = PathResult()
    t0 = time.perf_counter()

    def h(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    counter = 0
    open_set = [(h(start, goal), counter, start)]
    came_from = {start: None}
    closed: Set[Tuple[int, int]] = set()

    while open_set:
        _, _, current = heapq.heappop(open_set)
        if current in closed:
            continue
        closed.add(current)
        result.explored.append(current)
        if current == goal:
            result.found = True
            break
        for neighbor in maze.get_neighbors(current):
            if neighbor not in closed:
                counter += 1
                came_from[neighbor] = current
                heapq.heappush(open_set, (h(neighbor, goal), counter, neighbor))

    if result.found:
        result.path = _reconstruct_path(came_from, start, goal)
    result.nodes_explored = len(result.explored)
    result.path_length = len(result.path)
    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


GENERATORS = {
    "backtracker": ("递归回溯 (DFS)", generate_recursive_backtracker),
    "prim": ("Prim 算法", generate_prim),
    "kruskal": ("Kruskal 算法", generate_kruskal),
    "eller": ("Eller 算法", generate_eller),
}

SOLVERS = {
    "astar": ("A* 寻路", find_astar),
    "dijkstra": ("Dijkstra", find_dijkstra),
    "bfs": ("广度优先 (BFS)", find_bfs),
    "dfs": ("深度优先 (DFS)", find_dfs),
    "greedy": ("贪心最佳优先", find_greedy),
}


# ============================================================
# 终端渲染
# ============================================================

def render_maze(
    maze: Maze,
    path: Optional[List[Tuple[int, int]]] = None,
    explored: Optional[List[Tuple[int, int]]] = None,
    start: Optional[Tuple[int, int]] = None,
    goal: Optional[Tuple[int, int]] = None,
    title: str = "",
) -> str:
    """
    将迷宫渲染为彩色终端字符串。

    网格布局 (每个格子 2行×4列):
      角落在 (2r, 4c)
      内容在 (2r+1, 4c+1..4c+3) — 3字符宽
      垂直墙在 (2r+1, 4c) — 西墙
      垂直墙在 (2r+1, 4c+4) — 东墙
      水平墙在 (2r, 4c+1..4c+3) — 北墙
      水平墙在 (2r+2, 4c+1..4c+3) — 南墙
    """
    rows, cols = maze.rows, maze.cols
    height = 2 * rows + 1
    width = 4 * cols + 1

    grid = [[" "] * width for _ in range(height)]

    # 第一步：画墙壁线段
    for r in range(rows):
        for cc in range(cols):
            cell = (r, cc)
            gr, gc = 2 * r + 1, 4 * cc + 1

            if "N" in maze.walls[cell]:
                grid[gr - 1][gc] = "─"
                grid[gr - 1][gc + 1] = "─"
                grid[gr - 1][gc + 2] = "─"
            if "S" in maze.walls[cell]:
                grid[gr + 1][gc] = "─"
                grid[gr + 1][gc + 1] = "─"
                grid[gr + 1][gc + 2] = "─"
            if "W" in maze.walls[cell]:
                grid[gr][gc - 1] = "│"
            if "E" in maze.walls[cell]:
                grid[gr][gc + 3] = "│"

    # 第二步：画角落交叉点（使用迷宫结构判断，而非网格字符）
    for gr in range(0, height, 2):
        for gc in range(0, width, 2):
            if gc % 4 != 0:
                continue  # 跳过非格子边界点

            cr = gr // 2  # 角落下方的格子行号
            cc = gc // 4  # 角落右侧的格子列号

            up = False    # 角落上方是否有垂直墙
            down = False  # 角落下方是否有垂直墙
            left = False  # 角落左侧是否有水平墙
            right = False # 角落右侧是否有水平墙

            # 垂直墙（向上）：格子 (cr-1, cc-1) 的东墙 或 格子 (cr-1, cc) 的西墙
            if cr > 0:
                if cc > 0 and cc <= cols and "E" in maze.walls.get((cr - 1, cc - 1), set()):
                    up = True
                if cc < cols and "W" in maze.walls.get((cr - 1, cc), set()):
                    up = True

            # 垂直墙（向下）：格子 (cr, cc-1) 的东墙 或 格子 (cr, cc) 的西墙
            if cr < rows:
                if cc > 0 and cc <= cols and "E" in maze.walls.get((cr, cc - 1), set()):
                    down = True
                if cc < cols and "W" in maze.walls.get((cr, cc), set()):
                    down = True

            # 水平墙（向左）：格子 (cr-1, cc-1) 的南墙 或 格子 (cr, cc-1) 的北墙
            if cc > 0:
                if cr > 0 and "S" in maze.walls.get((cr - 1, cc - 1), set()):
                    left = True
                if cr < rows and "N" in maze.walls.get((cr, cc - 1), set()):
                    left = True

            # 水平墙（向右）：格子 (cr-1, cc) 的南墙 或 格子 (cr, cc) 的北墙
            if cc < cols:
                if cr > 0 and "S" in maze.walls.get((cr - 1, cc), set()):
                    right = True
                if cr < rows and "N" in maze.walls.get((cr, cc), set()):
                    right = True

            ch = " "
            if up and down and left and right:
                ch = "┼"
            elif down and left and right:
                ch = "┬"
            elif up and left and right:
                ch = "┴"
            elif up and down and right:
                ch = "├"
            elif up and down and left:
                ch = "┤"
            elif down and right:
                ch = "┌"
            elif down and left:
                ch = "┐"
            elif up and right:
                ch = "└"
            elif up and left:
                ch = "┘"
            elif left and right:
                ch = "─"
            elif up and down:
                ch = "│"

            grid[gr][gc] = ch

    # 第三步：标记探索过的格子
    if explored:
        for r, cc in explored:
            gr, gc = 2 * r + 1, 4 * cc + 1
            for i in range(3):
                if grid[gr][gc + i] == " ":
                    grid[gr][gc + i] = "·"

    # 第四步：标记路径
    if path:
        for r, cc in path:
            gr, gc = 2 * r + 1, 4 * cc + 1
            for i in range(3):
                grid[gr][gc + i] = "█"

    # 第五步：标记起点和终点
    if start:
        r, cc = start
        gr, gc = 2 * r + 1, 4 * cc + 1
        grid[gr][gc] = " "
        grid[gr][gc + 1] = "S"
        grid[gr][gc + 2] = " "
    if goal:
        r, cc = goal
        gr, gc = 2 * r + 1, 4 * cc + 1
        grid[gr][gc] = " "
        grid[gr][gc + 1] = "E"
        grid[gr][gc + 2] = " "

    # 渲染为彩色字符串
    lines = []
    if title:
        lines.append(c(Colors.BOLD + Colors.BRIGHT_CYAN, f"  {title}"))
        lines.append("")

    for row_idx, row in enumerate(grid):
        line_chars = []
        for col_idx, ch in enumerate(row):
            if start and row_idx == 2 * start[0] + 1 and col_idx == 4 * start[1] + 2:
                line_chars.append(c(Colors.BRIGHT_GREEN + Colors.BOLD, ch))
            elif goal and row_idx == 2 * goal[0] + 1 and col_idx == 4 * goal[1] + 2:
                line_chars.append(c(Colors.BRIGHT_RED + Colors.BOLD, ch))
            elif ch == "█":
                line_chars.append(c(Colors.BRIGHT_YELLOW + Colors.BOLD, ch))
            elif ch == "·":
                line_chars.append(c(Colors.DIM, ch))
            elif ch in "─│┌┐└┘├┤┬┴┼":
                line_chars.append(c(Colors.BRIGHT_BLUE, ch))
            else:
                line_chars.append(ch)
        lines.append("  " + "".join(line_chars))

    return "\n".join(lines)


def print_stats(result: PathResult, algo_name: str):
    total = result.path_length + result.nodes_explored
    efficiency = (result.path_length / total * 100) if total > 0 else 0
    print()
    print(c(Colors.BOLD + Colors.BRIGHT_CYAN, f"  📊 {algo_name} 统计"))
    print(c(Colors.BRIGHT_BLUE, "  " + "─" * 35))
    print(f"  找到路径: {'✅ 是' if result.found else '❌ 否'}")
    print(f"  路径长度: {c(Colors.BRIGHT_GREEN, str(result.path_length))} 步")
    print(f"  探索节点: {c(Colors.BRIGHT_YELLOW, str(result.nodes_explored))} 个")
    print(f"  路径效率: {c(Colors.BRIGHT_MAGENTA, f'{efficiency:.1f}%')} (路径/探索)")
    print(f"  耗时: {c(Colors.BRIGHT_CYAN, f'{result.time_ms:.2f}')} ms")


def print_comparison_table(results: Dict[str, PathResult]):
    print()
    print(c(Colors.BOLD + Colors.BRIGHT_CYAN, "  📋 算法对比"))
    print(c(Colors.BRIGHT_BLUE, "  " + "─" * 65))
    header = f"  {'算法':<16} {'路径长度':>8} {'探索节点':>8} {'效率':>8} {'耗时(ms)':>10}"
    print(c(Colors.BOLD, header))
    print(c(Colors.BRIGHT_BLUE, "  " + "─" * 65))
    for name, result in results.items():
        total = result.path_length + result.nodes_explored
        efficiency = (result.path_length / total * 100) if total > 0 else 0
        found_str = f"{result.path_length:>8}" if result.found else "    未找到"
        print(f"  {name:<16} {found_str} {result.nodes_explored:>8} {efficiency:>7.1f}% {result.time_ms:>10.2f}")
    print(c(Colors.BRIGHT_BLUE, "  " + "─" * 65))


# ============================================================
# 动画模式
# ============================================================

def animate_exploration(
    maze: Maze,
    result: PathResult,
    start: Tuple[int, int],
    goal: Tuple[int, int],
    title: str = "",
    speed: float = 0.02,
):
    sys.stdout.write("\033[2J\033[H")
    batch_size = max(1, len(result.explored) // 100)

    for i in range(0, len(result.explored), batch_size):
        batch = result.explored[:i + batch_size]
        output = render_maze(maze, explored=batch, start=start, goal=goal, title=title)
        sys.stdout.write("\033[H")
        sys.stdout.write(output)
        sys.stdout.write(f"\n  探索进度: {min(i + batch_size, len(result.explored))}/{len(result.explored)} 节点")
        sys.stdout.flush()
        time.sleep(speed)

    output = render_maze(maze, path=result.path, explored=result.explored, start=start, goal=goal, title=title)
    sys.stdout.write("\033[H")
    sys.stdout.write(output)
    print_stats(result, title)
    sys.stdout.flush()


# ============================================================
# 主程序
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="py-maze-lab: 终端迷宫生成器与寻路算法可视化",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                              # 默认 15x25 迷宫，A* 寻路
  %(prog)s -r 20 -c 40                  # 20 行 40 列迷宫
  %(prog)s -g prim -s dijkstra          # Prim 生成 + Dijkstra 寻路
  %(prog)s --compare                     # 对比所有寻路算法
  %(prog)s --animate                     # 动画模式
  %(prog)s --generate-only              # 只生成迷宫，不寻路
  %(prog)s -g kruskal --compare -r 10 -c 15

生成算法: backtracker, prim, kruskal, eller
寻路算法: astar, dijkstra, bfs, dfs, greedy
        """,
    )
    parser.add_argument("-r", "--rows", type=int, default=15, help="迷宫行数 (默认: 15)")
    parser.add_argument("-c", "--cols", type=int, default=25, help="迷宫列数 (默认: 25)")
    parser.add_argument("-g", "--generator", choices=list(GENERATORS.keys()), default="backtracker",
                        help="迷宫生成算法 (默认: backtracker)")
    parser.add_argument("-s", "--solver", choices=list(SOLVERS.keys()), default="astar",
                        help="寻路算法 (默认: astar)")
    parser.add_argument("--seed", type=int, default=None, help="随机种子")
    parser.add_argument("--compare", action="store_true", help="对比所有寻路算法")
    parser.add_argument("--animate", action="store_true", help="动画展示寻路过程")
    parser.add_argument("--speed", type=float, default=0.02, help="动画速度 (秒/帧)")
    parser.add_argument("--generate-only", action="store_true", help="只生成迷宫")
    parser.add_argument("--no-color", action="store_true", help="禁用颜色")
    parser.add_argument("--list", action="store_true", help="列出所有算法")

    args = parser.parse_args()

    global USE_COLOR
    if args.no_color:
        USE_COLOR = False

    if args.list:
        print(c(Colors.BOLD + Colors.BRIGHT_CYAN, "\n  🧩 py-maze-lab 可用算法\n"))
        print(c(Colors.BOLD, "  迷宫生成算法:"))
        for key, (name, _) in GENERATORS.items():
            print(f"    {c(Colors.BRIGHT_GREEN, key):<14} {name}")
        print()
        print(c(Colors.BOLD, "  寻路算法:"))
        for key, (name, _) in SOLVERS.items():
            print(f"    {c(Colors.BRIGHT_YELLOW, key):<14} {name}")
        print()
        return

    if args.rows < 2 or args.cols < 2:
        print(c(Colors.RED, "  ❌ 迷宫尺寸至少 2x2"))
        sys.exit(1)
    if args.rows > 50 or args.cols > 80:
        print(c(Colors.YELLOW, "  ⚠️  迷宫太大可能无法在终端完整显示"))

    gen_name, gen_func = GENERATORS[args.generator]
    maze = gen_func(args.rows, args.cols, args.seed)
    start = (0, 0)
    goal = (args.rows - 1, args.cols - 1)

    if args.generate_only:
        title = f"迷宫 ({args.rows}×{args.cols}) — {gen_name}"
        print(render_maze(maze, start=start, goal=goal, title=title))
        return

    if args.compare:
        title = f"迷宫 ({args.rows}×{args.cols}) — {gen_name}"
        results = {}
        for solver_key, (solver_name, solver_func) in SOLVERS.items():
            result = solver_func(maze, start, goal)
            results[solver_name] = result
            sys.stdout.write("\033[2J\033[H")
            print(render_maze(maze, path=result.path, explored=result.explored,
                            start=start, goal=goal, title=f"{title} — {solver_name}"))
            print_stats(result, solver_name)
            print()
            input(c(Colors.DIM, "  按 Enter 查看下一个算法..."))
        sys.stdout.write("\033[2J\033[H")
        print(render_maze(maze, start=start, goal=goal, title=title))
        print_comparison_table(results)
        print()
        return

    if args.animate:
        solver_name, solver_func = SOLVERS[args.solver]
        result = solver_func(maze, start, goal)
        title = f"迷宫 ({args.rows}×{args.cols}) — {gen_name} — {solver_name}"
        animate_exploration(maze, result, start, goal, title, args.speed)
        print()
        return

    solver_name, solver_func = SOLVERS[args.solver]
    result = solver_func(maze, start, goal)
    title = f"迷宫 ({args.rows}×{args.cols}) — {gen_name} — {solver_name}"
    print(render_maze(maze, path=result.path, explored=result.explored,
                      start=start, goal=goal, title=title))
    print_stats(result, solver_name)
    print()


if __name__ == "__main__":
    main()
