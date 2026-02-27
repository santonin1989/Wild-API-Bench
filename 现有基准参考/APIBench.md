# Gorilla: Large Language Model Connected with Massive APIs

> 论文链接：https://ar5iv.labs.arxiv.org/html/2305.15334

## 概述

Gorilla 是 UC Berkeley 发布的首个专注于 API 调用的 LLM，基于 LLaMA-7B 微调而成。在 API 调用任务上显著超越 GPT-4，并大幅减少幻觉问题。

## 数据集 APIBench

APIBench 是论文发布的基准数据集，包含三个来源：

| 来源 | API 数量 | 说明 |
|------|----------|------|
| TorchHub | 95 | 涵盖图像分类、分割、目标检测等 |
| TensorHub | 696 | 涵盖57个领域 |
| HuggingFace | 925 | 每个任务类别下载量前20的模型 |

每个 API 生成 10 条指令，共约 11,000 条指令-API 对。

## 评估方法

### AST 子树匹配
- 将生成的代码解析为 AST 树
- 检查是否与数据集中的 API 形成子树匹配
- 可区分：正确调用、错误调用、幻觉调用

### 幻觉检测
- 幻觉定义：调用的 API 不在数据集中任何 API 的子树中
- 即调用了完全不存在的工具

## 实验结果

### 零样本设置下的准确率

| 模型 | TorchHub | HuggingFace | TensorHub |
|------|----------|-------------|-----------|
| GPT-4 | 38.70% | 19.80% | 18.20% |
| Claude | 18.81% | 6.19% | 9.19% |
| **Gorilla** | **59.13%** | **71.68%** | **83.79%** |

Gorilla 零样本下比 GPT-4 准确率高 20.43%，幻觉率仅 6.98%（GPT-4 为 36.55%）。

### 检索增强效果

- 无检索的 Gorilla 零样本已很强
- 配合 Oracle 检索器可进一步提升到 91.26%（HuggingFace）
- BM25 和 GPT-Index 检索器在测试时加入反而可能降低性能

## 关键能力

1. **减少幻觉**：显著降低调用不存在 API 的问题
2. **适应文档变化**：检索感知训练使模型能适应 API 文档的更新
3. **约束推理**：能根据参数大小、精度等约束选择合适的 API

## 引用

```bibtex
@article{patil2023gorilla,
  title={Gorilla: Large Language Model Connected with Massive APIs},
  author={Patil, Shishir G. and Zhang, Tianjun and Wang, Xin and Gonzalez, Joseph E.},
  journal={arXiv preprint arXiv:2305.15334},
  year={2023}
}
```
