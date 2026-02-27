import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.glm5_client import generate_code
from src.evaluator import evaluate_model
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

# 运行评测
print("开始评测...")
benchmark_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'final_benchmark.jsonl')
stats = evaluate_model(benchmark_path, generate_code)

print(f"\n=== 评测结果 ===")
print(f"总数: {stats['total']}")
print(f"通过: {stats['passed']}")
print(f"失败: {stats['failed']}")
print(f"成功率: {stats['passed']/stats['total']:.2%}")
