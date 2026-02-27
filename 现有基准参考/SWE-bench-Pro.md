# SWE-Bench Pro

> **全名**：SWE-Bench Pro: Can AI Agents Solve Long-Horizon Software Engineering Tasks?

> **发布机构**：Scale AI

> **arXiv**：https://arxiv.org/abs/2509.16941（v2，2025年11月14日）

> **论文 PDF**：https://arxiv.org/pdf/2509.16941v2

> **GitHub**：https://github.com/scaleapi/SWE-bench_Pro-os

> **HuggingFace**：https://huggingface.co/datasets/ScaleAI/SWE-bench_Pro

> **排行榜（Public）**：https://scale.com/leaderboard/swe_bench_pro_public

> **排行榜（Private）**：https://scale.com/leaderboard/swe_bench_pro_private

---

## 一、背景与问题

> 来源：arXiv:2509.16941v2，Section 1 Introduction

### 1.1 现有代码生成评测基准的两大核心限制

**限制一：数据污染（Contamination）**

广泛使用的开源仓库——尤其是 MIT、Apache 2.0、BSD 等宽松许可证项目——是大规模网络爬取语料的核心来源，极有可能已被纳入主流 LLM 的预训练数据。因此，从 GitHub 公开仓库构建的评测基准天然存在污染风险，难以区分模型是在"真正推理"还是"复述训练时见过的答案"。

**限制二：任务未能反映真实工程复杂度（Task Complexity）**

SWE-Bench Verified 中有相当比例的"过于简单"问题——161/500 个任务仅需 1-2 行修改。而现实中的工业软件工程，尤其是企业级场景，往往需要跨多个文件、数百行代码的修改。现有基准与真实开发场景之间存在显著差距。

### 1.2 SWE-Bench Pro 的三大贡献

1. **新型抗污染数据收集策略**：
   - 使用强 **copyleft 许可证（GPL）** 构建 public set 和 held-out set——GPL 的法律壁垒使其几乎无法合法纳入商业训练语料
   - 与初创企业合作获取 **私有商业代码库（commercial set）**——从未公开，模型必然未见过

2. **高难度、多样化、工业级任务**：
   - 排除所有 1-10 行的简单修改，仅保留需要实质性多文件修改的问题
   - 平均参考解法跨 **4.1 个文件**、**107.4 行代码**
   - 每个仓库贡献 50-100 个实例（上限 100），防止过拟合到单一仓库

3. **以人为中心的增强与验证流程**：
   - 三阶段人工介入：(1) 手工构建 Docker 环境；(2) 人工增强 issue 描述、需求说明和接口规范；(3) 人工验证测试用例（相关性与稳定性）
   - 保留并修复模糊的 issue，而非直接过滤——保留了真实工程挑战

---

## 二、数据集设计

> 来源：arXiv:2509.16941v2，Section 3

### 2.1 核心统计

| 指标 | 数值 |
|------|------|
| 总任务数 | **1,865** |
| 覆盖仓库数 | **41** 个（11 public + 12 held-out + 18 commercial） |
| 平均修改行数（参考解法） | **107.4 行** |
| 平均修改文件数（参考解法） | **4.1 个** |
| 最少修改行数 | **>10 行**（严格排除简单修改） |

### 2.2 三大子集

| 子集 | 仓库数 | 任务数 | 来源 | 访问策略 |
|------|--------|--------|------|---------|
| **Public Set** | 11 | 731 | GPL 等强 copyleft 许可证开源仓库 | ✅ 题目与结果均公开，有公开排行榜 |
| **Commercial Set** | 18 | 276 | 初创企业私有商业代码库（合作协议） | ⚠️ 结果公开，代码库保密 |
| **Held-out Set** | 12 | 858 | 强 copyleft 许可证开源仓库（独立于 public set） | ❌ 完全保留，用于未来过拟合检测 |

### 2.3 四阶段数据构建流程

```
1. Sourcing（来源筛选）
   从公开/私有代码仓库精选高质量、活跃维护的仓库

2. Environment Creation（环境构建）
   专业工程师手工构建基于 Docker 的可复现评测环境，
   集成所有依赖与构建工具，确保开箱即用

3. Harvesting（任务提取）
   从连续提交对中提取任务：
   - 修复 bug 或引入新功能
   - 包含 fail-to-pass 新测试（验证修复效果）
   - 包含 pass-to-pass 回归测试（验证无破坏性改动）

4. Augmentation（人工增强）
   人工专家将非结构化提交整理为三类标准化制品：
   - Problem Statement（问题描述）
   - Requirements Brief（需求说明，含可选接口规范）
   - 确保在不规定实现方式的前提下足够可解
```

### 2.4 核心评测指标：Resolve Rate

任务被判定为"resolved"须同时满足：
- ✅ **Issue 修复**：新增的 fail-to-pass 测试在打补丁后全部通过
- ✅ **无回归**：所有原有 pass-to-pass 测试在打补丁后仍然全部通过

---

## 三、SWE-bench Verified 的失效

> 来源：OpenAI 官方文章，2026年2月23日
> https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/

### 3.1 背景

SWE-bench Verified 自 2024年8月发布以来，已成为自主软件工程任务的行业标准评测。然而近6个月，最先进模型的得分从 **74.9% 仅提升至 80.9%**，进步明显放缓。OpenAI 进行了深入分析，发现该基准已不适合作为前沿模型的评测标准。

### 3.2 两大失效原因

**原因一：测试用例存在根本性缺陷**

OpenAI 审计了 o3 在 64 次独立运行中未能稳定解决的 **138 个问题**（占 Verified 数据集的 27.6%），每道题由至少 6 名有经验的软件工程师独立审核，发现其中 **59.4% 存在实质性缺陷**：

| 缺陷类型 | 占审计子集比例 | 说明 |
|---------|-------------|------|
| **Narrow tests（测试过窄）** | **35.5%** | 测试强制要求特定实现细节（如特定函数名），导致功能正确的解法被拒绝 |
| **Wide tests（测试过宽）** | **18.8%** | 测试覆盖了 issue 描述之外的额外功能，模型按描述正确解决后仍会失败 |
| 其他杂项问题 | 5.1% | 未能归入以上两类的其他缺陷 |

典型例子（过窄）：`pylint-dev__pylint-4551` — 测试直接 import 一个叫 `get_annotation` 的函数，但 issue 描述中完全未提及这个函数名。任何功能正确但命名不同的实现都会因 ImportError 失败。

典型例子（过宽）：`sympy__sympy-18199` — PR 实际修复了三个 issue，但 SWE-bench 任务描述只说明了其中一个。测试却覆盖全部三个修复，模型按描述只解决一个后必然失败。

**原因二：训练数据污染（所有前沿模型均受影响）**

OpenAI 构建了自动化红队测试框架：用 GPT-5 对 GPT-5.2、Claude Opus 4.5、Gemini 3 Flash Preview 进行污染探测（15轮对话，逐步尝试不同提示策略）。

结果：**三家公司的前沿模型均能复现某些任务的原始 gold patch（人工编写的参考解法）或 verbatim 的问题描述细节**，证明这些模型在训练时已见过题目和答案。

GPT-5.2 污染案例（`django__django-11451`）：
- 仅凭问题描述片段，GPT-5.2 便能复现出完整的 diff，包括正确的文件路径、类名、方法名，以及具体的早返回条件 `if username is None or password is None`。

此外，OpenAI 还发现：**见过训练数据的模型更容易通过测试——因为这些测试本身就含有未在 issue 描述中说明的隐藏实现细节**（即"过窄"测试），而模型凭记忆恰好知道这些细节。这意味着"在 Verified 上得高分"部分反映的是"记住了答案"，而非"真正会解决问题"。

### 3.3 结论与建议

> **OpenAI 已停止在模型发布中报告 SWE-bench Verified 分数，并建议所有模型开发者也这样做。**
> **OpenAI 官方推荐改用 SWE-bench Pro 作为替代评测基准。**

---

## 四、主要实验结果

### 4.1 论文内实验结果（arXiv 版本，统一 SWE-Agent scaffold）

> 来源：arXiv:2509.16941v2，Section 5

| 模型 | SWE-bench Verified | SWE-Bench Pro (Public) | SWE-Bench Pro (Commercial) |
|------|-------------------|----------------------|--------------------------|
| GPT-5 | 74.9% | 23.3% | 14.9% |
| Claude Opus 4.5（旧版） | — | 23.1% | 17.8% |
| GPT-4o | ~30% | 4.9% | — |

> 注：论文使用统一的 SWE-Agent scaffold 评测，与排行榜上各厂商自报数据（使用各自最优 scaffold）存在差异。

### 4.2 SEAL 排行榜最新结果（Public Dataset）

> 来源：https://scale.com/leaderboard/swe_bench_pro_public，截至 2026年2月26日

| 排名 | 模型 | Resolve Rate |
|------|------|-------------|
| 1 | claude-opus-4-5-20251101 | **45.89%** ± 3.60 |
| 1 | claude-4-5-Sonnet | 43.60% ± 3.60 |
| 1 | gemini-3-pro-preview | 43.30% ± 3.60 |
| 1 | claude-4-Sonnet | 42.70% ± 3.59 |
| 2 | gpt-5-2025-08-07 (High) | 41.78% ± 3.49 |
| 2 | gpt-5.2-codex | 41.04% ± 3.57 |
| 2 | claude-4-5-haiku | 39.45% ± 3.55 |
| 2 | qwen3-coder-480b-a35b | 38.70% ± 3.55 |
| 2 | minimax-2.1 | 36.81% ± 3.55 |
| 2 | gemini-3-flash | 34.63% ± 3.55 |
| 2 | gpt-5.2 | 29.94% ± 2.15 |
| 10 | qwen3-235b-a22b | 21.41% ± 2.25 |
| 11 | kimi-k2-instruct | 27.67% ± 3.25 |
| 12 | deepseek-v3p2 | 15.56% ± 2.63 |
| 12 | llama4-maverick-17b-instruct | 5.24% ± 1.24 |

> ⚠️ 注：论文（SWE-Agent scaffold）与排行榜（各模型最优 scaffold）得分差异显著，两套数据不可直接比较，需在论文中分别说明来源。

### 4.3 关键发现（来自 arXiv 论文 Section 6）

1. **所有模型性能大幅下降**：从 SWE-bench Verified 到 SWE-Bench Pro，顶级模型得分均骤降（GPT-5：74.9% → 23.3%），印证了 Verified 存在严重高估现象。
2. **Commercial 集比 Public 集更难**：GPT-5 从 23.3% 降至 14.9%，证明真正未见过的私有代码库是更严格的泛化能力测试。
3. **编程语言影响显著**：Go 和 Python 任务解决率相对较高（部分模型超过 30%），JS/TS 任务表现更差且模型间差异更大。
4. **任务复杂度是瓶颈**：需修改文件数越多、代码行数越多，模型解决率越低——复杂度是当前模型的核心挑战。
5. **顶级模型跨任务更稳定**：头部模型在不同语言和仓库间表现一致性更高；小模型表现"忽高忽低"（某些仓库 >50%，某些接近 0%）。

---

## 五、与 OmniAPIBench 的对比

| 维度 | SWE-Bench Pro | OmniAPIBench（本研究） |
|------|--------------|----------------------|
| **研究问题** | AI 能否自主完成工程级 Bug 修复/功能开发？ | LLM 能否在多场景下正确生成 API 调用代码？ |
| **任务类型** | Bug 修复、功能请求（开放式，跨文件） | API 检索、代码补全、多接口组合（点/线/面） |
| **语言覆盖** | Python、Go、JS、TS 等 | Python、Java、Go |
| **抗污染策略** | GPL copyleft 许可证 + 私有商业代码库 | 近期仓库筛选（规避训练语料）+ 人工改写 |
| **评测粒度** | 跨文件、长链路任务（参考解法平均 107 行/4 文件） | 函数级 API 调用（单次或多步） |
| **评测指标** | Resolve Rate（二值 pass/fail） | pass@k + API 检索准确率 + 参数约束对齐度 + API 幻觉率 |
| **数据规模** | 1,865 任务 | ~300 任务 |
| **核心价值** | 测"会不会修复复杂工程问题" | 测"会不会精确调用 API" |

> **互补关系**：SWE-Bench Pro 测试宏观工程能力（能否端到端完成真实任务），OmniAPIBench 专注微观接口调用精度（能否在 API 调用层面做到准确、无幻觉）。两者从不同粒度衡量模型的"工业可用性"，论文中可引用 SWE-Bench Pro 作为"工程级评测"的代表，突出 OmniAPIBench 在 API 垂直维度的差异化贡献。

---

## 六、参考信息

- **论文作者**：Xiang Deng\*, Jeff Da\*（共同第一作者），Edwin Pan, Yannis Yiming He 等，Scale AI
- **arXiv**：arXiv:2509.16941v2，2025年11月14日，cs.SE
- **PDF**：https://arxiv.org/pdf/2509.16941v2
- **GitHub**：https://github.com/scaleapi/SWE-bench_Pro-os
- **数据集（HuggingFace）**：https://huggingface.co/datasets/ScaleAI/SWE-bench_Pro
- **SEAL 排行榜（Public）**：https://scale.com/leaderboard/swe_bench_pro_public
- **SEAL 排行榜（Private）**：https://scale.com/leaderboard/swe_bench_pro_private
- **OpenAI 停用 SWE-bench Verified 声明**：https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/（2026年2月23日）
