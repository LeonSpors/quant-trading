# Source map at 7e59327

The complete snapshot contained 367 tracked files. Local syntax analysis examined 185 candidates and returned 2,428 nodes and 7,655 links. This portable subset keeps 2,114 code nodes from 178 paths and 5,956 links between them. It excludes commentary, unresolved endpoints and nonstandard labels. The service worker and Vite configuration have file entries without extracted symbols.

The remaining 189 paths have no retained nodes. The inventory lists 177 of them, including documentation, images, build files and configuration. Twelve workflow documents are counted only. Use git ls-tree -r --name-only 7e59327 for the full inventory. No semantic document or image analysis was performed.

## Find neighbors

In [graph.json](graph.json), each node is a repository path, label and line. Edges hold two zero-based node indices around a relation. The source graph is undirected. Inspect both ends and confirm call direction in source. Run this Python snippet from the repository root.

```python
import json
from pathlib import Path
g = json.loads(Path(".agents/graph/graph.json").read_text())
nodes = g["nodes"]
target = "gateway/realtime.py"
for a, relation, b in g["edges"]:
    if target in (nodes[a][0], nodes[b][0]) and nodes[a][0] != nodes[b][0]:
        print(nodes[a], relation, nodes[b])
```

## Starting points

- Follow public events through gateway/following.py and gateway/realtime.py. Check quote depth in p28/books.py.
- Compare gateway/selection.py with gateway/portfolio.py and gateway/ui/tracking.tsx for forward results.
- Trace access checks from gateway/app.py to gateway/connections.py. Check both Compose files for network exposure.
- Start research reviews in code/qtlib.py and backtesting/checklist.md.

Check git diff --name-only 7e59327 HEAD for drift. Dynamic routes, runtime state and data flow require separate verification.
