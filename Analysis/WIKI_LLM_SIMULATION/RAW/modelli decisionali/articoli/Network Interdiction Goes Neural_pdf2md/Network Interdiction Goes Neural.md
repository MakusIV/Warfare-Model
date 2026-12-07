---
fonte: Network Interdiction Goes Neural.pdf
pagine: 1-3 di 17
convertito: 2026-11-22
strumenti: docling, openbmb/minicpm-ocr1.0, nessun VLM
nota: descrizioni di figura generate da un modello, non dato certo
---

<!-- pagina 1 -->

## Network Interdiction Goes Neural

## Lei Zhang

Department of Computer Science Virginia Tech zhanglei@vt.edu

## Chang-Tien Lu

Department of Computer Science Virginia Tech clu@vt.edu

## Zhiqian Chen

Department of Computer Science and Engineering Mississippi State University zchen@cse.msstate.edu

## Liang Zhao

Department of Computer Science Emory University liang.zhao@emory.edu

## Abstract

Network interdiction problems are combinatorial optimization problems involving two players: one aims to solve an optimization problem on a network, while the other seeks to modify the network to thwart the first player's objectives. Such problems typically emerge in an attacker-defender context, encompassing areas such as military operations, disease spread analysis, and communication network management. The primary bottleneck in network interdiction arises from the high time complexity of using conventional exact solvers and the challenges associated with devising efficient heuristic solvers. GNNs, recognized as a cutting-edge methodology, have shown significant effectiveness in addressing single-level CO problems on graphs, such as the traveling salesman problem, graph matching, and graph edit distance. Nevertheless, network interdiction presents a bi-level optimization challenge, which current GNNs find difficult to manage. To address this gap, we represent network interdiction problems as Mixed-Integer Linear Programming (MILP) instances, then apply a multipartite GNN with sufficient representational capacity to learn these formulations. This approach ensures that our neural network is more compatible with the mathematical algorithms designed to solve network interdiction problems, resulting in improved generalization. Through two distinct tasks, we demonstrate that our proposed method outperforms theoretical baseline models and provides advantages over traditional exact solvers.

## 1 Introduction

In recent years, graph neural networks (GNNs) have exhibited promise in combinatorial optimization (CO) problems, with graphs being the preferred representation due to the discrete nature of most CO problems and the ubiquity of network data in real-world applications. For example, GNNs have also demonstrated effectiveness in CO problems such as Traveling Salesman Problem (TSP) [20], graph matching [11, 17], and graph edit distance [1]. GNNs' inductive bias makes them well-suited for encoding graph-structured data, benefiting from permutation invariance and sensitivity to input sparsity. Efforts have also been made to understand the limitations and underlying mechanisms of GNNs in CO problems [3, 27, 10], and to integrate GNNs with classical methods like beam search [15] or tree search [18] for improved performance.

Beyond the realm of CO problems where the optimization is unilateral, real-world scenarios often involve adversarial settings requiring two levels of optimization. For instance, in a power grid system, it is not only important to design the network for maximum throughput (single level) but also to identify critical points where a compromise on the design of the network would cause the most

<!-- pagina 2 -->

significant damage (bi-level). This situation represents a more generalized CO problem with two competing roles: the follower aims to solve a CO problem on a fixed network, while the leader attempts to modify the network itself in a manner conflicting with the follower's objectives. This generic scenario is known as network interdiction.

Traditional network interdiction solvers are commonly categorized as exact solvers and heuristic solvers [24]. Exact solvers aim to identify optimal solutions, necessitating the resolution of complex mathematical problems, typically NP-hard, which involves exploring a combinatorial space of potential network modifications and assessing their impact on the follower's solution [8, 25]. As the network size increases, the exponential growth in the number of potential modifications results in computational complexity that exceeds polynomial time bounds. Conversely, heuristic solvers are algorithms designed to efficiently find good, if not optimal, solutions more quickly than exact methods. However, due to the complexity and variability of these problems-such as diverse assumptions, a vast solution space, and inherent problem intricacies-it's uncommon for a pure heuristic solver to be effective. Instead, combining heuristic modules with traditional algorithms offers greater promise [24]. GNN-based machine learning methods, which have shown effectiveness in conventional unilateral CO problems[4], are clearly strong candidates for serving as heuristic modules in solving network interdiction problems more efficiently.

While it may seem intuitive to employ GNNs for addressing network interdiction problems, their application in this domain remains underexplored due to several challenges. Firstly, there is no effective representation method for network interdiction instances. For a GNN to learn to solve network interdiction problems, it must be able to encode all relevant information, including that of both the leader and the follower, in an attributed graph, and distinguish between instances with different solutions. Secondly, there is no theoretical guarantee that GNNs can be trained to perform algorithmically and generalize in solving network interdiction problems. Recent studies have shown that GNNs excel in certain CO tasks because they "align" with dynamic programming (DP) [27]. Given that DP or analogous polynomial-time heuristics can solve numerous CO problems, GNNs offer potential for generalization and extrapolation in these areas [10]. Unfortunately, network interdiction problems do not align with DP, making previous GNN for CO unable to be trivially used for network interdiction.

This paper proposes a new computational framework to solve the network interdiction problem. To do so, we answer two key questions: 1) Can GNNs provide effective representation for network interdiction problems, and if so, what theoretical assurances exist? 2) If the alignment between DP and GNN does not justify the utilization of GNNs for network interdiction problems, what alternative rationale does? To answer these two questions, we leverage existing research on the expressive capabilities of GNNs while accounting for the unique attributes of network interdiction problems and their conventional solution methodologies. Specifically, we employ a multipartite graph structure to comprehensively represent network interdiction problems and develop a novel GNN model tailored for multipartite graphs, termed MMILP-GNN. This proposed framework demonstrates that the MMILP-GNN model, supplemented with the random feature trick, offers sufficient representation power for network interdiction problems. Furthermore, by design, the framework aligns with traditional algorithms used to solve network interdiction problems, thereby not only fitting the training data but also demonstrating a degree of generalization ability.

## 2 Preliminaries

A network interdiction problem typically includes two players engaging in a game of max-min or min-max on a defined graph. One player, commonly referred to as the follower or defender, aims to optimize a standard CO problem on the graph, such as identifying the shortest path or maximizing the maximum flow between two nodes. The other player, often known as the leader or attacker, manipulates the network on which the follower operates, strategically disrupting the follower's objective by actions like removing edges that should be connected in the graph or adding costs to existing edges. Formally, we define an instance of a network interdiction problem as follows.

Definition 2.1 (Network Interdiction Problem). The general form of a max-min network interdiction problem is defined as:

$$\max \Theta ( x ) \quad s . t . \quad x \in X ,$$

<!-- pagina 3 -->

where x represents the leader/attacker's variable. The objective function of the interdiction Θ(x) is defined as the minimization of another function:

$$\Theta ( x ) = \min f ( x , y ) \quad s . t . \ \ y \in Y ( x ) ,$$

where y represents the follower/defense variables, f(x, y) represents the follower/defender's objective function (affected by the leader/attacker's action x), and Y (x) is the set of feasible actions that the follower/defender can do for a given x.

A min-max network interdiction problem is essentially the reverse of the max-min network interdiction problem, where the outer objective is now minimization, and the inner objective is maximization.

Example 2.1 (Shortest Path Interdiction).

$$\max_{\mathbf{x} \in X} \left\{\min_{\mathbf{y} \in Y(\mathbf{x})} \sum_{(i, j) \in A} (c_{i, j} + d_{i, j} x_{i, j}) y_{i, j} \right\} \quad s.t. \quad x \in \{0, 1\}^{|A|} : \sum_{(i, j) \in A} x_{i, j} \leq \gamma, \quad T \mathbf{y} = \mathbf{b}, \quad y \geq 0, \tag{3}$$

Eq. (3) illustrates the mathematical formulation of the shortest-path network interdiction problem. In this context, x = {x<sub>i,j</sub>}<sub>(i,j)∈E</sub> is a binary decision vector indicating interdicted edges, with E being the network's edge set. Here, c<sub>i,j</sub> denotes the length of the edge, d<sub>i,j</sub> represents the additional length if edge (i, j) is interdicted, y(i, j) indicates whether the edge exists in the network, and γ is the budget constraint on the number of interdictions.

Traditional exact solvers: Branch-and-Bound (BB) and Benders decomposition are two fundamental traditional exact methods for solving network interdiction problems. Compared to Benders decomposition, BB is more versatile and applicable to a wide range of network interdiction problems [9]. The problems that BB can handle are normally defined in MILPs, which can be formulated as

$$\min _ { x \in \mathbb { R } ^ { n } } c ^ { T } x , \ \text{s.t. } ; A x \circ b , l \leq x \leq u , x _ { j } \in \mathbb { Z } , \forall j \in I .$$

For general MILPs, the worst-case complexity can be similarly exponential, as the algorithm may need to consider an exponential number of subproblems in the search space. Efforts have been made to represent general LPs and MILPs using a bipartite graph structure and then utilize GNNs to estimate solutions [5, 6, 12], but these methods have not yet been applied to network interdiction problems.

## 3 Proposed Framework

This section outlines the process of transforming a network interdiction problem into input suitable for a neural network, along with elucidating the neural network's architecture. To ensure the model's generalization ability, in Section 3.1, we process the problem instances into the Mixed Integer Linear Programming (MILP) form that BB can handle, following traditional methods. Given that GNNs have shown effectiveness in learning branching strategies [4], this approach simplifies the reasoning task for the GNN. These MILP formulations are then translated into multipartite graphs, capturing essential characteristics of the scenarios as outlined in Section 3.2. Subsequently, we propose a multipartite graph neural network, MMILP-GNN, tailored for estimating optimal interdiction decisions on the induced multipartite graphs rather than the original competitive network between the leader and follower, as elucidated in Section 3.3. More detailed theoretical rationale is provided in Section 4.

## 3.1 Preprocess Network Interdiction Instances

As the initial step in solving network interdiction problems, our aim is to process the problem instances using traditional methods up to the point where these methods become inadequate, leaving the challenging part to GNNs. As illustrated in Example 2.1, we have already transformed the problem instances into a constrained optimization problem. However, this format is not suitable for neural networks due to the nested two levels of optimization. To simplify this, we employ the "dualize-and-combine" approach. First, we derive the dual formulation of the inner problem with a fixed leader decision variable (in Example 2.1's case, the variable x), ensuring that both players' problems align in the same optimization direction. Subsequently, we release the leader decision variable as a decision vector, converting the whole problem into a single-level MILP.

It is noteworthy that the network interdiction problems addressed in this paper, represented by Eq. (3), involve a followers' problem that lends itself to being modeled as a convex optimization problem.
