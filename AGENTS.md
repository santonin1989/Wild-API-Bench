# AGENTS.md - API Bench Development Guide

## Project Overview

This is an LLM API benchmark system for evaluating code generation capabilities on programming tasks extracted from HTTPie source code. It tests models like GLM-5, DeepSeek, Kimi, Gemini on Python code generation tasks.

## Directory Structure

```
my-api-bench/
├── demo/
│   ├── .env              # API keys (ZHIPU_API_KEY, DEEPSEEK_API_KEY, etc.)
│   ├── Dockerfile        # Sandboxed evaluation container
│   ├── data/
│   │   ├── api_mining_results.jsonl   # Raw API mining results
│   │   └── final_benchmark.jsonl      # Evaluation dataset (22 tasks)
│   ├── src/
│   │   ├── __init__.py    # Loads dotenv
│   │   ├── client.py      # Unified LLM client (get_client function)
│   │   └── evaluator.py   # Benchmark runner with Docker sandbox
│   └── scripts/
│       ├── run_benchmark.py  # CLI entry point
│       └── scan_api.py       # API scanning script
```

## Build / Run Commands

### Install Dependencies

```bash
pip install requests python-dotenv openai google-genai
```

### Run Benchmark

```bash
# From project root
python demo/scripts/run_benchmark.py <model>

# Examples
python demo/scripts/run_benchmark.py kimi
python demo/scripts/run_benchmark.py deepseek
python demo/scripts/run_benchmark.py glm5
python demo/scripts/run_benchmark.py gemini
```

### Test Individual Client

```bash
python demo/src/client.py <model> [model_version]

# Examples
python demo/src/client.py kimi
python demo/src/client.py kimi kimi-k2.5
```

### Build Docker Sandbox (for secure test execution)

```bash
docker build -t llm-eval-sandbox demo/
```

### Run Single Evaluation Task Manually

```bash
# Test a single instruction
python -c "
import sys
sys.path.insert(0, 'demo')
from src.client import get_client

generate = get_client('kimi')
result = generate('实现一个函数，计算两个数的和。')
print(result)
"
```

## Code Style Guidelines

### Type Hints

- Use type hints for all function parameters and return values
- Use `typing` module for complex types (List, Dict, Optional, etc.)

```python
# Good
def get_client(model: str, model_version: str = None) -> callable:
    ...

# Avoid
def get_client(model, model_version=None):
    ...
```

### Imports

- Standard library imports first
- Third-party imports second
- Local imports third
- Use absolute imports from `src` package

```python
import os
import sys
import json

from openai import OpenAI
from google import genai

from src.client import get_client
from src.evaluator import evaluate_model
```

### Naming Conventions

- **Functions/Variables**: snake_case
- **Classes**: PascalCase
- **Constants**: UPPER_SNAKE_CASE
- **Private functions**: prefix with underscore `_`

```python
MODELS = {...}  # Constant

def get_client(model: str):  # Function
    ...

class BenchmarkRunner:  # Class
    ...
```

### Error Handling

- Use specific exception types
- Provide meaningful error messages
- Use try/except sparingly, only when necessary

```python
# Good
if model not in MODELS:
    raise ValueError(f"不支持的模型: {model}. 支持的模型: {list(MODELS.keys())}")

api_key = os.environ.get(env_key, "")
if not api_key:
    raise ValueError(f"API key is required. Set {env_key} environment variable.")

try:
    result = subprocess.run(...)
except subprocess.TimeoutExpired:
    return False, "Evaluation Timeout in Docker"
except Exception as e:
    return False, f"Docker Execution Error: {str(e)}"
```

### Docstrings

- Use triple quotes for docstrings
- Describe function purpose, parameters, and return value

```python
def run_test_in_docker(generated_code, test_code):
    """
    将代码注入 Docker 容器运行，确保 host 主机安全。
    
    Args:
        generated_code: Model generated Python code
        test_code: Test code to verify the solution
    
    Returns:
        Tuple of (is_passed: bool, feedback: str)
    """
```

### Path Handling

- Always use `os.path` for path operations
- Use `os.path.dirname(os.path.abspath(__file__))` for relative paths

```python
# Good - adding parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Good - constructing paths
benchmark_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'final_benchmark.jsonl')
```

### Configuration

- Store API keys in `.env` file (do NOT commit to git)
- Use `python-dotenv` for loading
- Define model configurations in a central MODELS dict

```python
MODELS = {
    "glm5": {
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-5",
        "env_key": "ZHIPU_API_KEY",
    },
    ...
}
```

### Docker Security

- Always use `--rm` for cleanup
- Use `--network none` for isolated execution when possible
- Set appropriate timeouts (10 seconds typical)

```python
subprocess.run([
    "docker", "run", "--rm", "-i",
    "--network", "none",
    "llm-eval-sandbox",
    "python3", "-c", full_script
], capture_output=True, text=True, timeout=10)
```

### JSON Data Handling

- Use UTF-8 encoding when reading/writing JSONL files
- Always handle potential JSON parse errors

```python
with open(benchmark_path, 'r', encoding='utf-8') as f:
    for line in f:
        case = json.loads(line)
        ...
```

## Environment Variables

Required API keys (set in `.env` or environment):

| Variable | Description |
|----------|-------------|
| `ZHIPU_API_KEY` |智谱AI GLM-5 |
| `DEEPSEEK_API_KEY` | DeepSeek (via SiliconFlow) |
| `MOONSHOT_API_KEY` | Kimi |
| `GEMINI_API_KEY` | Google Gemini |
| `MINIMAX_API_KEY` | MiniMax (via SiliconFlow) |
| `QWEN_API_KEY` | Qwen (via SiliconFlow) |
| `SEED_API_KEY` | ByteDance Seed |

## Adding New Models

To add a new model:

1. Add entry to `MODELS` dict in `src/client.py`
2. Include base_url, default_model, and env_key
3. If using OpenAI-compatible API, no additional code needed
4. If using different SDK (like Gemini), add conditional logic in `get_client()`

## Testing Approach

- Tests run in Docker sandbox for security
- Each benchmark task has instruction, ground_truth, test_code, and metadata
- Pass@1 metric: single generation pass rate
- Use `final_benchmark.jsonl` as the evaluation dataset
