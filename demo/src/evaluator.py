import json
import subprocess
import tempfile
import os

def run_test_in_docker(generated_code, test_code):
    """
    将代码注入 Docker 容器运行，确保 host 主机安全。
    """
    # 合并代码
    full_script = f"{generated_code}\n\n{test_code}"
    
    # 巧妙利用 docker run 的标准输入功能，无需创建临时文件
    try:
        result = subprocess.run(
            [
                "docker", "run", "--rm", "-i", 
                "--network", "none",            # 禁用网络（可选，增加安全性）
                "llm-eval-sandbox", 
                "python3", "-c", full_script
            ],
            capture_output=True,
            text=True,
            timeout=10 # 增加一点时间给容器启动
        )
        
        is_passed = (result.returncode == 0)
        # 如果报错，返回 stderr；如果通过，返回内容
        feedback = result.stderr if not is_passed else result.stdout
        return is_passed, feedback
        
    except subprocess.TimeoutExpired:
        return False, "Evaluation Timeout in Docker"
    except Exception as e:
        return False, f"Docker Execution Error: {str(e)}"

def evaluate_model(benchmark_path, model_api_func):
    """
    benchmark_path: final_benchmark.jsonl 的路径
    model_api_func: 一个调用大模型并返回代码字符串的函数
    """
    stats = {"total": 0, "passed": 0, "failed": 0}
    
    with open(benchmark_path, 'r', encoding='utf-8') as f:
        for line in f:
            case = json.loads(line)
            stats["total"] += 1
            
            print(f"评测中 [{stats['total']}]: {case['instruction'][:30]}...")
            
            # 1. 获取模型生成的答案
            generated_answer = model_api_func(case['instruction'])
            
            # 2. 运行测试代码
            is_passed, error_msg = run_test_in_docker(generated_answer, case['test_code'])
            
            if is_passed:
                stats["passed"] += 1
                print("✅ 通过")
            else:
                stats["failed"] += 1
                print(f"❌ 失败: {error_msg}")
                
    return stats

# 使用示例
# stats = evaluate_model('demo/final_benchmark.jsonl', my_llm_call_function)
# print(f"最终 Pass@1 成功率: {stats['passed']/stats['total']:.2%}")