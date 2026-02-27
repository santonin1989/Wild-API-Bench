import ast
import os
import json
import argparse
from pathlib import Path

class APISceneDetector(ast.NodeVisitor):
    def __init__(self, file_path, source_code):
        self.file_path = file_path
        self.lines = source_code.split('\n')
        self.candidates = []

    def visit_Call(self, node):
        # 扩展探测关键词，覆盖你提到的 OS 和第三方库维度
        interesting_keywords = {
            'requests', 'session', 'auth', 'headers', 'post', 'get',  # RESTful
            'os', 'path', 'subprocess', 'shutil', 'open',            # OS/Filesystem
            'pd', 'df', 'numpy', 'np'                               # Data Libs
        }
        
        func_name = ""
        if isinstance(node.func, ast.Attribute):
            func_name = node.func.attr
        elif isinstance(node.func, ast.Name):
            func_name = node.func.id

        if any(kw in func_name.lower() for kw in interesting_keywords):
            # 记录上下文：向上 8 行（捕捉逻辑准备），向下 5 行（捕捉处理逻辑）
            start_line = max(0, node.lineno - 9)
            end_line = min(len(self.lines), node.lineno + 5)
            context = "\n".join(self.lines[start_line:end_line])
            
            self.candidates.append({
                "file_relative_path": self.file_path,
                "line": node.lineno,
                "function_called": func_name,
                "context_snippet": context
            })
        self.generic_visit(node)

def scan_project(project_root):
    root_path = Path(project_root).resolve()
    all_results = []
    
    # 排除常见的非代码目录
    exclude_dirs = {'.git', '__pycache__', 'tests', 'docs', 'venv'}
    
    for py_file in root_path.rglob('*.py'):
        if any(ex in py_file.parts for ex in exclude_dirs):
            continue
            
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                code = f.read()
                tree = ast.parse(code)
                # 使用相对路径记录，方便在论文中展示
                relative_path = py_file.relative_to(root_path)
                detector = APISceneDetector(str(relative_path), code)
                detector.visit(tree)
                all_results.extend(detector.candidates)
        except Exception as e:
            print(f"⚠️ 无法解析文件 {py_file}: {e}")
            
    return all_results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="非侵入式 API 调用场景扫描器")
    parser.add_argument("target_path", help="要扫描的 Python 项目根目录路径")
    parser.add_argument("--output", default="api_mining_results.jsonl", help="结果输出文件名")
    
    args = parser.parse_args()
    
    print(f"🔍 正在扫描项目: {args.target_path}")
    results = scan_project(args.target_path)
    
    with open(args.output, 'w', encoding='utf-8') as f:
        for item in results:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    
    print(f"✨ 扫描完成！在 {args.target_path} 中发现 {len(results)} 个潜在场景。")
    print(f"结果已保存至: {os.path.abspath(args.output)}")