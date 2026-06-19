import json, traceback
from graphify.build import build_from_json
from graphify.cluster import cluster, score_all
from graphify.analyze import god_nodes, surprising_connections, suggest_questions
from graphify.report import generate
from graphify.export import to_json
from pathlib import Path

try:
    # Merge AST + semantic
    ast = json.loads(Path('graphify-out/.graphify_ast.json').read_text(encoding='utf-8'))
    sem = json.loads(Path('graphify-out/.graphify_semantic.json').read_text(encoding='utf-8'))

    seen = {n['id'] for n in ast['nodes']}
    merged_nodes = list(ast['nodes'])
    for n in sem['nodes']:
        if n['id'] not in seen:
            merged_nodes.append(n)
            seen.add(n['id'])

    extraction = {
        'nodes': merged_nodes,
        'edges': ast['edges'] + sem['edges'],
        'hyperedges': sem.get('hyperedges', []),
        'input_tokens': 0, 'output_tokens': 0,
    }
    Path('graphify-out/.graphify_extract.json').write_text(json.dumps(extraction, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"Extract: {len(merged_nodes)} nodes, {len(extraction['edges'])} edges")

    # Build graph
    G = build_from_json(extraction, root='C:/Users/pedro/projects/ClaudeCode/morning-dashboard')
    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    communities = cluster(G)
    cohesion = score_all(G, communities)
    tokens = {'input': 0, 'output': 0}
    gods = god_nodes(G)
    surprises = surprising_connections(G, communities)
    labels = {cid: 'Community ' + str(cid) for cid in communities}
    questions = suggest_questions(G, communities, labels)

    detection = {'total_files': 6, 'total_words': 2326, 'files': {}}
    report = generate(G, communities, cohesion, labels, gods, surprises, detection, tokens, '.', suggested_questions=questions)
    Path('graphify-out/GRAPH_REPORT.md').write_text(report, encoding='utf-8')
    to_json(G, communities, 'graphify-out/graph.json')
    print(f"Done: {len(communities)} communities")
except Exception:
    traceback.print_exc()
