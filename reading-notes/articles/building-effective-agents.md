# Building Effective Agents 阅读笔记

## 文章信息

- 来源：Anthropic
- 发布日期：2024-12-19
- 原文：[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- 阅读日期：2026-11-28
- 标签：Agent、Workflow、Agent Architecture、Tool Calling、Harness Engineering

## 1. 文章核心观点

### 1.1 优先选择简单的解决方案

使用 LLM 构建应用时，应从最简单的方案入手，通过评测判断其是否能够满足业务需求，只有在现有方案无法达到预期效果时，才逐步增加系统复杂度。

并不是所有 LLM 应用都需要 Agent。

对于流程明确、执行路径固定的任务，Workflow 往往更加稳定、可控；对于执行步骤难以提前确定的开放式任务，Agent 的自主决策能力才更有价值。

构建 Agent 本质上是一种 Trade-off：以额外的延迟（Latency）和运行成本（Cost），换取更好的任务表现。Token 消耗是成本的重要组成部分，但不是全部成本。

### 1.2 正确使用 SDK 和 Framework

Agent SDK 和开发框架能够简化模型调用、工具定义、响应解析和工作流编排。

但额外的抽象层也可能掩盖底层的 Prompt、模型响应和执行逻辑，增加调试难度。

因此，学习 Agent 时应先尝试直接使用 LLM API 或基础模型 SDK，理解底层机制，再使用 LangChain、LangGraph 等框架提高开发效率。

### 1.3 Augmented LLM（增强型大模型）

Agentic System 的基础是 Augmented LLM，即在 LLM 的基础上引入外部能力：

- Retrieval：检索外部知识，补充上下文。
- Tools：调用外部工具，与环境进行交互。
- Memory：保存和召回历史信息，为后续任务提供参考。

这些能力需要根据实际业务场景进行设计，并通过清晰、易于使用的接口提供给模型。

MCP 是接入外部工具和资源的一种标准化方式，但不是构建 Agent 的必要条件。

## 2. 核心概念

### 2.1 Workflow（工作流）

LLM 和工具按照开发者预先定义的代码路径进行编排和执行。

整个系统的执行结构主要由开发者控制，LLM 负责完成其中的具体任务。

### 2.2 Agent（智能体）

LLM 能够根据任务目标和环境反馈，动态决定自身的执行流程和工具使用方式，并对任务的完成方式保持一定的自主控制权。

### 2.3 Workflow 与 Agent 的区别

| 对比维度 | Workflow | Agent |
| --- | --- | --- |
| 执行路径 | 由开发者预先定义 | 由 LLM 动态决定 |
| 决策方式 | 在预设流程和规则内运行 | 根据环境反馈自主决策 |
| 可控性 | 较高 | 相对较低 |
| 灵活性 | 相对较低 | 较高 |
| 适用场景 | 任务明确、流程稳定 | 开放式、执行步骤难以预知的任务 |

两者最本质的区别在于执行过程的决策权，而不是是否使用 LLM、是否调用工具，或者是否存在循环。

Workflow 中也可以包含由 LLM 执行的分类、路由和动态任务分解。

Agent 也可以受到开发者设置的工具权限、预算和停止条件约束。

实际工程中，两者并不是互斥关系，可以将 Workflow 和 Agent 组合使用。

## 3. 架构与设计模式

### 3.1 Workflow: Prompt Chaining（提示词链）

![Prompt Chaining](image.png)

将一个任务拆分成多个固定的子任务，每一次 LLM 调用都会处理上一次调用的输出，并将结果传递给下一个步骤。

可以在中间步骤添加程序化检查（Gate），例如格式校验、规则验证或其他条件判断，确保输出满足后续节点的输入要求。

**适用场景：**

能够提前拆分为明确步骤的任务。

**优点：**

- 将复杂任务拆解为简单任务，降低单次 LLM 调用的难度。
- 可以在中间节点进行验证，提高可控性。

**缺点：**

- 多次串行调用会增加整体延迟。
- 前置步骤的错误可能传递到后续步骤。

**示例：**

先生成技术文档大纲，对大纲进行结构检查，再根据大纲生成正文。

### 3.2 Workflow: Routing（路由）

![Routing](image-1.png)

通过 LLM、分类模型或程序规则对输入进行分类，并将其分发到特定的后续处理路径。

这种方式实现了关注点分离（Separation of Concerns），不同类别的任务可以使用不同的 Prompt、工具和模型。

**适用场景：**

输入具有可识别的类别，且不同类别需要不同的处理方式。

**优点：**

- 提高 Prompt 的针对性。
- 避免多个不同任务之间的相互干扰。
- 可以根据任务复杂程度选择不同模型，降低运行成本。

**缺点：**

- 依赖分类结果的准确性。
- 分类错误可能导致任务进入错误的处理流程。

**示例：**

将用户请求分为技术咨询、退款申请和订单查询，并路由到不同的处理模块。

也可以将简单问题交给小模型，将复杂问题交给能力更强的大模型。

### 3.3 Workflow: Parallelization（并行化）

![Parallelization](image-2.png)

将多个 LLM 调用并行执行，再通过程序对结果进行聚合。

主要分为两种方式：

#### Sectioning（分段）

将一项任务拆分为多个相互独立的子任务，并行执行后汇总结果。

例如在代码审查任务中，分别检查：

- 安全漏洞。
- 业务逻辑正确性。
- 性能问题。
- 代码规范。

#### Voting（投票）

对同一个任务进行多次推理，获取不同的输出结果，再通过投票或其他聚合机制提高判断的可靠性。

例如让多个审查器独立判断同一处代码是否存在安全漏洞。

**适用场景：**

- 子任务之间相互独立，可以并行处理。
- 需要从多个角度对同一结果进行验证。

**优点：**

- 并行执行可以降低整体等待时间。
- 多角度分析有助于提高任务表现。

**缺点：**

- 增加模型调用次数和运行成本。
- 需要额外的结果聚合逻辑。
- 多次投票并不能保证最终结果一定正确。

### 3.4 Workflow: Orchestrator-workers（协调器—工作器）

![Orchestrator-workers](image-3.png)

由中央 LLM（Orchestrator）根据具体输入动态分解任务，将子任务委派给不同的 Worker LLM，最后对执行结果进行汇总。

执行过程：

1. Orchestrator 分析用户任务。
2. 根据任务动态生成子任务。
3. 将子任务委派给 Worker。
4. Worker 执行具体任务。
5. Orchestrator 汇总各个 Worker 的执行结果。

**与 Parallelization 的区别：**

Parallelization 中的子任务通常由开发者提前确定，而 Orchestrator-workers 中的子任务由 LLM 根据实际输入动态决定。

两者都可以采用并行执行，因此是否并行并不是它们的本质区别。

**适用场景：**

无法提前确定具体需要哪些子任务的复杂任务。

**优点：**

- 能够根据不同输入动态调整任务分解策略。
- 支持专业化分工。
- 具有较强的灵活性。

**缺点：**

- 增加任务规划、分发和结果汇总的复杂度。
- 如果 Orchestrator 的规划存在问题，可能影响所有后续 Worker。

**示例：**

在代码审查任务中，Orchestrator 根据 PR 的 Diff 动态判断需要审查哪些文件、依赖关系以及潜在风险，再将具体任务分配给 Worker。

虽然这种模式具有动态任务分解能力，但其整体的协调、委派和汇总结构仍然是预先设计的，因此原文将其归类为 Workflow。

### 3.5 Workflow: Evaluator-optimizer（评估—优化）

![Evaluator-optimizer](image-4.png)

一个 LLM 负责生成结果，另一个 LLM 负责评估结果并提供反馈，生成端根据反馈修改结果，形成迭代优化循环。

执行过程：

1. Generator 生成初始结果。
2. Evaluator 对结果进行评估。
3. 如果结果符合要求，则结束任务。
4. 如果结果不符合要求，则提供修改反馈。
5. Generator 根据反馈重新生成结果。

**适用场景：**

- 存在相对明确的评价标准。
- 评估器能够提供有效的反馈。
- 多轮迭代能够实际改善结果质量。

**优点：**

- 能够通过反馈不断优化输出结果。
- 将生成与评估职责分离。

**缺点：**

- 多轮迭代会增加延迟和成本。
- Evaluator 自身也可能产生误判。
- 如果缺少停止条件，可能出现重复迭代。

**工程扩展：**

可以结合静态规则、自动化测试等客观验证手段，并设置最大迭代次数、时间预算和成本预算。

不能简单地认为通过 LLM 评估就代表结果一定正确。

### 3.6 Autonomous Agent（自主智能体）

![Autonomous Agent](image-5.png)

随着 LLM 能力不断增强，模型逐渐具备理解复杂输入、推理、规划、工具调用和错误恢复等能力。

Agent 虽然能够处理复杂任务，但其核心实现机制并不一定复杂，本质上可以是一个根据环境反馈循环调用工具的 LLM。

基本执行流程：

```text
用户目标
   ↓
LLM 决策
   ↓
工具调用（Action）
   ↓
获取环境反馈（Observation）
   ↓
判断是否完成任务
   ├── 未完成：继续决策与执行
   └── 已完成：输出最终结果
```

Agent 在执行任务时，需要不断从环境中获取实际反馈，并根据反馈决定下一步行动，而不是完全依赖模型自身的推测。

**适用场景：**

- 执行步骤难以提前确定的任务。
- 需要不断与外部环境进行交互的任务。
- 需要根据执行结果动态调整策略的任务。

**优点：**

- 具有较强的自主性和灵活性。
- 能够处理复杂的开放式任务。

**缺点：**

- 执行路径难以预测。
- 容易出现错误累积。
- 可能重复调用工具或陷入循环。
- 运行成本和延迟相对难以控制。

因此，工具接口、工具文档、环境反馈、停止条件以及运行时约束都十分重要。

### 3.7 架构模式总结

| 模式 | 核心机制 | 适用场景 |
| --- | --- | --- |
| Prompt Chaining | 固定步骤串行处理 | 文档生成、固定流程 |
| Routing | 根据输入选择处理路径 | 请求分类、模型路由 |
| Parallelization | 并行执行与结果聚合 | 多维度分析、多次投票 |
| Orchestrator-workers | 动态任务分解与委派 | 复杂任务、动态规划 |
| Evaluator-optimizer | 评估反馈与迭代优化 | 内容优化、代码修复 |
| Autonomous Agent | 基于环境反馈自主决策 | 开放式任务、自主探索 |

以上模式并不是互斥关系。

一个完整的系统可以在外层使用 Workflow 控制整体执行流程，并在部分节点内部使用自主 Agent Loop。

> 本节架构图片均来自 Anthropic 原文。

## 4. 工程实践

### 4.1 Agent 的三个核心设计原则

Anthropic 总结了三个核心原则：

1. Simplicity（简洁性）：保持 Agent 设计简单，避免引入没有实际收益的复杂机制。
2. Transparency（透明度）：使 Agent 的规划和执行过程能够被观察和理解。
3. ACI（Agent-Computer Interface）：通过完善的工具接口、文档和测试，提高 Agent 使用工具的可靠性。

成功的关键不是构建最复杂的系统，而是构建最符合自身需求的系统。

应当从简单的 Prompt 入手，通过全面评测不断优化，只有在简单方案无法满足需求时，才引入多步骤 Workflow 或 Agent。

### 4.2 ACI（Agent-Computer Interface）

ACI 可以类比传统软件中的 HCI（Human-Computer Interaction），只不过接口的使用者从人类变成了 Agent。

工具不仅需要正确实现业务功能，还需要让 LLM 能够理解并正确使用。

原文给出了一个关于文件路径的例子：

当 Agent 切换工作目录后，使用相对路径调用文件工具容易产生错误。

将工具接口修改为要求传入绝对路径后，可以减少这类错误。

这说明可以通过约束工具接口，从设计层面降低模型犯错的概率，而不是完全依赖 Prompt 告诉模型不要犯错。

工具设计需要注意以下方面：

- 工具名称和参数应当具有明确的语义。
- 工具之间的职责边界应该清晰。
- 提供详细的参数说明、调用示例以及使用限制。
- 尽量选择模型容易生成、程序容易校验的数据格式。
- 在执行工具之前进行参数校验和权限检查。
- 通过实际测试发现模型调用工具时容易出现的问题，并反向优化工具接口。

### 4.3 Agent Runtime 与可控性

Agent 在自主执行任务的过程中，可能出现无限循环、重复调用、错误累积和运行成本失控等问题。

原文强调了环境反馈、人工介入、停止条件以及沙箱测试的重要性。

结合此前学习的 Harness Engineering，可以进一步引入以下工程机制：

| 机制 | 作用 |
| --- | --- |
| Step Budget | 限制 Agent 最大执行步数 |
| Token Budget | 限制模型调用的 Token 消耗 |
| Timeout | 控制任务和工具调用的最长执行时间 |
| Checkpoint | 保存任务状态，支持断点恢复 |
| Retry | 对可恢复的执行错误进行重试 |
| Tool Whitelist | 限制 Agent 可以调用的工具范围 |
| Human-in-the-loop | 在关键节点引入人工审核 |
| Trace | 记录执行过程、工具调用与状态流转 |
| Sandbox | 隔离代码执行及其他具有副作用的操作 |

这些机制可以由 Agent Runtime 或 Harness 统一管理，使模型在一定的约束范围内进行自主决策。

注：上述机制属于结合 Harness Engineering 的工程化延伸，并非原文逐项提出的规范。

### 4.4 Agent 的典型应用场景

原文附录讨论了客户服务和 Coding Agent 两类应用。

这两类应用具有一些共同特点：

- 需要调用外部工具。
- 能够从环境中获得反馈。
- 具有相对明确的任务目标和成功标准。

以 Coding Agent 为例，可以通过代码检索、静态分析和自动化测试等工具获取客观反馈，并根据这些反馈不断调整修复方案。

但是，即使自动化测试通过，也不能保证所有业务逻辑和架构设计都是正确的，因此仍然需要必要的人工审查。

### 4.5 通过评测决定是否增加复杂度

实际开发中，可以先建立简单方案作为 Baseline，再逐步引入不同的机制：

```text
Single LLM Call
        ↓
Augmented LLM
        ↓
Workflow
        ↓
Agent
        ↓
Multi-Agent
```

上述顺序是一种可选的工程实践思路，并不意味着所有系统都必须经过这些阶段。

每增加一种机制，都需要通过评测判断是否带来了实际收益。

例如对于代码审查 Agent，可以使用以下评测指标：

- Precision：精确率。
- Recall：召回率。
- F1 Score：精确率和召回率的调和平均值。
- False Positive Rate：误报率。
- Latency：执行延迟。
- Token Cost：Token 消耗与运行成本。

只有新增机制能够带来可衡量的任务收益，并且运行成本处于可接受范围内，才有理由保留该机制。

## 5. 与已有项目的联系

结合此前学习的 EvoAgent（DiffSentinel），可以发现该系统融合了多种 Agent 设计模式。

### 5.1 架构模式对应关系

| 文章中的设计模式 | EvoAgent 中的对应设计 |
| --- | --- |
| Augmented LLM | LLM + Tool + Context + Memory |
| Prompt Chaining | Runtime 各个执行阶段之间的顺序流转 |
| Parallelization | Security 与 Reliability Worker 并行执行 |
| Orchestrator-workers | Lead 动态生成 Assignment 并进行任务委派 |
| Evaluator-optimizer | Critic、Reflection 与 Worker 返工 |
| Autonomous Agent | Worker 内部基于工具反馈的有界执行循环 |
| Stopping Conditions | 步数、Token、时间等预算限制 |
| Transparency | Trace 记录消息交互与状态流转 |
| ACI | 工具定义、参数规范以及最小特权工具白名单 |

### 5.2 Workflow 与 Agent 的混合架构

EvoAgent 的整体架构可以从两个层面理解：

**外层：Workflow**

由开发者预先定义整体代码审查流程：

```text
Lead / Planner
       ↓
Worker Execution
       ↓
Critic
       ↓
Reflection
       ↓
Final Report
```

外层流程负责组织不同角色之间的协作，并对整个任务的执行过程进行控制。

**内层：Agent**

Worker 内部通过有界 Agent Loop，根据任务目标和工具反馈自主决定下一步行动。

```text
Assignment
     ↓
LLM Decision
     ↓
Tool Calling
     ↓
Observation
     ↓
继续执行或结束
```

因此，EvoAgent 可以理解为 Workflow 与 Agent 相结合的混合架构。

这种架构既保留了 LLM 处理具体任务时的灵活性，又能够通过 Runtime Harness 对整体执行过程进行约束。

### 5.3 Evaluator-optimizer 与反馈迭代

EvoAgent 中的 Critic、Reflection 和 Worker 返工机制，可以对应文章中的 Evaluator-optimizer 模式。

- Worker：生成候选审查结果。
- Critic：对候选结果进行独立评估和质疑。
- Reflection：将评估反馈转化为具体修改指导。
- Worker：根据修改指导重新执行任务。

通过最大返工次数和运行预算控制，防止评估优化过程无限循环。

### 5.4 工程设计启发

EvoAgent 并不是单纯地堆叠多个 LLM，而是将任务规划、任务执行、独立评估和反馈优化等职责进行分离，并通过 Harness 统一管理运行状态、上下文、执行预算和容错机制。

从这篇文章的角度来看，这种架构设计是否合理，最终仍然需要通过评测证明，而不能仅凭系统的复杂程度判断其技术价值。

> 本节基于此前对 EvoAgent 的学习与复盘进行概念对照，并非本次重新核验源码后的结论。

## 6. 个人思考与总结

### 6.1 Agent 的自主性并不是越高越好

Agent 的自主性应该与任务的不确定性相匹配。

对于执行流程明确、业务规则稳定的任务，使用确定性的程序逻辑或 Workflow 可能更加可靠。

对于需要探索、试错、动态规划以及与环境交互的任务，Agent 的自主决策能力才更容易体现价值。

因此，在设计系统时，需要根据业务场景决定哪些部分交给程序控制，哪些部分交给 LLM 决策。

### 6.2 Workflow 与 Agent 可以相互补充

实际的 Agent 系统不一定需要完全自主运行。

可以将确定性的业务规则、权限约束、状态流转和停止条件交给程序，将难以通过代码预先定义的语义判断、任务规划和工具选择交给 LLM。

通过这种方式，在自主性和可控性之间取得平衡。

### 6.3 Multi-Agent 不一定优于 Single Agent

多智能体架构能够实现任务分工、独立审查和结果验证，但也会引入额外的模型调用、上下文传递、任务协调和结果聚合成本。

如果任务本身并不复杂，Multi-Agent 可能无法带来足够的性能提升，甚至可能由于错误传递和协作问题降低系统表现。

因此，应当通过 Baseline 对比和消融实验判断 Multi-Agent 架构是否确实有效。

### 6.4 Agent 开发不仅是 Prompt Engineering

一个可靠的 Agent 系统还涉及：

- Tool Engineering
- Context Engineering
- Memory Management
- Harness Engineering
- State Management
- Error Recovery
- Security
- Evaluation

LLM 提供推理和决策能力，而工程机制决定了这些能力能否稳定地转化为实际任务结果。

### 6.5 学习框架之前应该理解底层机制

后续学习 LangChain、LangGraph 等框架时，不应该仅仅停留在 API 的调用层面。

应当理解：

- LLM 请求是如何构造的。
- Messages 和 Prompt 是如何组织的。
- Tool Calling 是如何实现的。
- Observation 是如何返回给模型的。
- Agent Loop 是如何循环执行的。
- State 和 Checkpoint 是如何管理的。
- Context 和 Memory 是如何构建的。

可以先使用基础模型 SDK 实现一个简单的 Agent，再使用成熟框架复现相同功能，对比两者在抽象层、开发成本和可控性方面的差异。

## 7. 待解决的问题

- [ ] 如何不依赖 LangChain 和 LangGraph，使用原生模型 SDK 实现一个最小 Agent Loop？
- [ ] Tool Calling 在底层是如何实现的？
- [ ] 如何设计高质量的工具接口，并降低模型错误调用工具的概率？
- [ ] 如何通过评测确定 Single LLM、Workflow 和 Agent 各自的适用边界？
- [ ] RAG 的检索质量如何影响 Agent 的决策效果？
- [ ] 如何使用 LangGraph 实现状态管理、条件路由、循环和 Checkpoint？
- [ ] Multi-Agent 相比 Single Agent 是否具有稳定的性能收益？如何设计消融实验？
- [ ] Agent 的长期记忆应该如何写入、检索、更新和淘汰？
- [ ] 如何构建一套完整的 Agent Evaluation 体系？

---

## 参考资料

- [Anthropic — Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
