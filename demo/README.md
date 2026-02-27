# API Bench Demo

基于 HTTPie 源码的编程能力评测基准。

## 项目简介

本项目从 HTTPie 源码中萃取真实的编程任务，生成评测基准数据集，用于评估大语言模型的代码生成能力。

## 目录结构

```
demo/
├── .env              # 环境变量配置
├── Dockerfile        # 评测容器配置
├── data/
│   ├── api_mining_results.jsonl   # 原始 API 探测结果
│   └── final_benchmark.jsonl      # 评测数据集
├── src/
│   ├── glm5_client.py   # 智谱 GLM-5 API 客户端
│   └── evaluator.py      # 评测运行器
└── scripts/
    ├── run_benchmark.py  # 运行评测脚本
    └── scan_api.py      # API 扫描脚本
```

## 快速开始

### 1. 安装依赖

```bash
pip install requests python-dotenv
```

### 2. 配置 API Key

从 [智谱AI开放平台](https://bigmodel.cn) 获取 API Key，然后：

```bash
# 方式一：直接编辑 .env 文件
echo 'ZHIPU_API_KEY="your-api-key"' > demo/.env

# 方式二：设置环境变量
export ZHIPU_API_KEY="your-api-key"
```

### 3. 运行评测

```bash
cd /Users/zhengtongzhou/my-api-bench
python demo/scripts/run_benchmark.py
```

## 数据集格式

每条评测数据包含以下字段：

| 字段 | 说明 |
|------|------|
| `instruction` | 任务描述（中文） |
| `ground_truth` | 参考实现代码 |
| `test_code` | 验证脚本 |
| `metadata` | 元信息（难度、领域、能力要求） |

### metadata 说明

```json
{
  "difficulty": "easy|medium|hard",
  "domain": "RESTful|OS|Library",
  "competency": ["异常处理", "标准库熟练度", ...]
}
```

## 领域分布

- **RESTful**: HTTP 请求处理、认证、Cookie、会话管理
- **OS**: 文件系统、路径处理、配置文件
- **Library**: 编码检测、JSON 处理、版本比较

## Docker 评测（可选）

项目支持在隔离容器中运行测试，确保安全：

```bash
# 构建镜像
docker build -t llm-eval-sandbox demo/

# 评测脚本会自动使用 Docker 运行测试代码
```

## 扩展使用

### 使用其他模型

修改 `demo/src/glm5_client.py`，替换为其他 API 客户端：

```python
from src.evaluator import evaluate_model

# 使用 OpenAI
def my_model_api(instruction):
    # 调用你的模型
    return generated_code

stats = evaluate_model('demo/data/final_benchmark.jsonl', my_model_api)
```

### 添加新评测题目

1. 运行 API 扫描获取源码片段：
   ```bash
   python demo/scripts/scan_api.py
   ```

2. 手动在 `data/final_benchmark.jsonl` 中添加新条目，或编写脚本批量转换。

## 评测指标

- **Pass@1**: 单次生成通过率
- **统计信息**: 总数、通过数、失败数

## 注意事项

1. API 调用会产生费用，请合理设置 `max_tokens` 和超时时间
2. 某些测试需要网络访问，确保 Docker 容器有网络权限
3. 评测数据集持续更新，欢迎提交 PR 补充

## License

MIT
