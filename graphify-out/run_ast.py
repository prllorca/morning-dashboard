import json, traceback
from graphify.extract import collect_files, extract
from pathlib import Path

try:
    files = list(Path('C:/Users/pedro/projects/ClaudeCode/morning-dashboard').glob('*.py'))
    print(f"Found {len(files)} Python files")
    result = extract(files, cache_root=Path('C:/Users/pedro/projects/ClaudeCode/morning-dashboard'))
    Path('graphify-out/.graphify_ast.json').write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"AST: {len(result['nodes'])} nodes, {len(result['edges'])} edges")
except Exception:
    traceback.print_exc()
