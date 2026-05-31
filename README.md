# 🧩 py-maze-lab

**终端迷宫生成器与寻路算法可视化工具**

在终端中生成迷宫，并用彩色 Unicode 字符可视化展示不同寻路算法的工作过程。纯 Python 实现，零依赖。

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ 特性

- **4 种迷宫生成算法**：递归回溯、Prim、Kruskal、Eller
- **5 种寻路算法**：A*、Dijkstra、BFS、DFS、贪心最佳优先
- **彩色终端渲染**：Unicode Box Drawing 字符绘制精美迷宫
- **路径可视化**：显示探索过程（灰色）和最终路径（黄色）
- **算法对比模式**：在同一迷宫上对比所有寻路算法的效率
- **动画模式**：逐步展示寻路算法的探索过程
- **零依赖**：纯 Python 标准库实现

## 🚀 安装

无需安装任何依赖，直接下载运行：

```bash
git clone https://github.com/52pojie01/py-maze-lab.git
cd py-maze-lab
```

或直接下载单文件：

```bash
curl -O https://raw.githubusercontent.com/52pojie01/py-maze-lab/main/maze_lab.py
```

## 📖 使用方法

### 基本用法

```bash
# 默认：15×25 迷宫 + A* 寻路
python3 maze_lab.py

# 指定迷宫大小
python3 maze_lab.py -r 20 -c 40

# 选择生成算法和寻路算法
python3 maze_lab.py -g prim -s dijkstra

# 设置随机种子（可复现）
python3 maze_lab.py --seed 42
```

### 算法对比

```bash
# 在同一迷宫上对比所有寻路算法
python3 maze_lab.py --compare

# 指定迷宫大小和生成算法
python3 maze_lab.py -g kruskal --compare -r 10 -c 15
```

### 动画模式

```bash
# 动画展示 A* 寻路过程
python3 maze_lab.py --animate

# 调整动画速度
python3 maze_lab.py --animate --speed 0.05

# 用 Dijkstra 算法动画
python3 maze_lab.py -s dijkstra --animate -r 10 -c 20
```

### 其他选项

```bash
# 只生成迷宫，不寻路
python3 maze_lab.py --generate-only

# 列出所有可用算法
python3 maze_lab.py --list

# 禁用颜色（用于管道或文件重定向）
python3 maze_lab.py --no-color
```

## 🎨 效果展示

### 默认模式（A* 寻路）

```
  迷宫 (10×15) — 递归回溯 (DFS) — A* 寻路

  ┌───┬───────┬───────┬───────────────────────────┬───────────┐
  │ S │███ ███│███ ███│··· ··· ███ ███ ███ ███ ███│··· ··· ···│
  │   │       │       │   ┌───┐   ┌───────────┐   │    ───┐   │
  │███│███│███│███│███│···│···│███│··· ··· ···│███│··· ···│···│
  │       │       │   │       │   └───┐    ───┘   ├───────┘   │
  │███ ███│███ ███│███│··· ···│███ ███│··· ███ ███│███ ███ ███│
  ├───────┴───┬───┘   │   ┌───┴───┐   └───┐    ───┤   ┌───    │
  │··· ··· ···│███ ███│···│███ ███│███ ███│███ ███│███│███ ███│
  ...

  📊 A* 寻路 统计
  ───────────────────────────────────
  找到路径: ✅ 是
  路径长度: 92 步
  探索节点: 127 个
  路径效率: 42.0% (路径/探索)
  耗时: 0.28 ms
```

### 算法对比

```
  📋 算法对比
  ─────────────────────────────────────────────────────────────────
  算法                   路径长度     探索节点       效率     耗时(ms)
  ─────────────────────────────────────────────────────────────────
  A* 寻路                  35       38    47.9%       0.12
  Dijkstra               35       40    46.7%       0.08
  广度优先 (BFS)             35       40    46.7%       0.14
  深度优先 (DFS)             35       48    42.2%       0.12
  贪心最佳优先                 35       35    50.0%       0.08
  ─────────────────────────────────────────────────────────────────
```

## 🧠 算法说明

### 迷宫生成算法

| 算法 | 特点 | 可视化风格 |
|------|------|-----------|
| **递归回溯 (DFS)** | 长走廊，路径曲折，死胡同少 | 蜿蜒曲折 |
| **Prim** | 分支多，短路径多 | 均匀分散 |
| **Kruskal** | 各区域风格一致 | 随机均匀 |
| **Eller** | 逐行生成，内存效率高 | 规律有序 |

### 寻路算法

| 病法 | 最优性 | 特点 |
|------|--------|------|
| **A*** | ✅ 最短 | 启发式搜索，效率最高 |
| **Dijkstra** | ✅ 最短 | 无启发函数，均匀扩展 |
| **BFS** | ✅ 最短 | 逐层扩展，简单可靠 |
| **DFS** | ❌ 不保证 | 深度优先，可能绕远路 |
| **贪心最佳优先** | ❌ 不保证 | 只看目标方向，最快但不最优 |

### 统计指标说明

- **路径长度**：从起点到终点的步数
- **探索节点**：算法访问过的格子总数
- **路径效率**：路径长度 / (路径长度 + 探索节点)，越高越好
- **耗时**：算法执行时间（毫秒）

## 🔧 技术说明

### 迷宫表示

- 使用 2D 网格，每个格子记录四面墙的状态
- 迷宫生成后保证任意两点可达（完美迷宫）
- 起点：左上角 (0,0)，终点：右下角 (rows-1, cols-1)

### 渲染原理

- 每个格子占 2 行 × 4 列字符空间
- 使用 Unicode Box Drawing 字符绘制墙壁：`┌ ─ ┐ │ └ ┘ ├ ┤ ┬ ┴ ┼`
- ANSI 颜色：蓝色墙壁、绿色起点、红色终点、黄色路径、灰色探索

### 纯 Python 实现

- 使用 `heapq` 实现优先队列（A*、Dijkstra、贪心）
- 使用 `collections.deque` 实现 BFS 队列
- 并查集用于 Kruskal 算法
- ANSI 转义序列实现终端颜色

## 📋 命令行参数

```
参数              说明                          默认值
-r, --rows       迷宫行数                       15
-c, --cols       迷宫列数                       25
-g, --generator  生成算法 (backtracker/prim/    backtracker
                 kruskal/eller)
-s, --solver     寻路算法 (astar/dijkstra/      astar
                 bfs/dfs/greedy)
--seed           随机种子                       随机
--compare        对比所有寻路算法                否
--animate        动画模式                       否
--speed          动画速度 (秒/帧)               0.02
--generate-only  只生成迷宫                     否
--no-color       禁用颜色                       否
--list           列出所有算法                    否
```

## 📄 License

MIT License. 详见 [LICENSE](LICENSE) 文件。

## 🙏 致谢

灵感来源于：
- [PathFinding.js](https://github.com/qiao/PathFinding.js) — 路径寻找算法可视化库
- [pymaze](https://github.com/jostbr/pymaze) — Python 迷宫生成与求解
- [TheAlgorithms/Python](https://github.com/TheAlgorithms/Python) — Python 算法实现集合
