"""
ARIA v0.9.0 End-to-End API Test
Run from repo root: python test_api.py
"""
import urllib.request
import urllib.parse
import json

BASE = "http://localhost:8000"

def req(path, method="GET", body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body else None
    r = urllib.request.urlopen(
        urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    )
    return json.loads(r.read())

# 1. Health
h = req("/api/health")
print(f"[OK] Health: {h['status']}")

# 2. Login
login = req("/api/auth/login", method="POST", body={"email": "demo@aria.health", "password": "password123"})
token = login["access_token"]
print(f"[OK] Login: token length={len(token)}")

# 3. List workflows
wfs_resp = req("/api/workflows/?per_page=100", token=token)
wfs = wfs_resp.get("items", wfs_resp) if isinstance(wfs_resp, dict) else wfs_resp
print(f"[OK] Workflows: {len(wfs)} seeded workflows")
for w in wfs[:3]:
    print(f"       - {w['name']} [{w.get('category','?')}] {w['status']}")

# 4. Execute first workflow
if wfs:
    wf_id = wfs[0]["id"]
    exec_result = req("/api/executions/", method="POST", body={"workflow_id": wf_id, "inputs": {}}, token=token)
    print(f"[OK] Execution: status={exec_result['status']}, id={exec_result['id'][:8]}...")
    nr = exec_result.get("outputs", {}).get("node_results", {})
    print(f"     node_results keys: {list(nr.keys())[:5]}")

# 5. Marketplace
mkt_resp = req("/api/marketplace/", token=token)
mkt = mkt_resp.get("items", mkt_resp) if isinstance(mkt_resp, dict) else mkt_resp
print(f"[OK] Marketplace: {len(mkt)} listings")

# 6. My stats
stats = req("/api/users/me/stats", token=token)
print(f"[OK] Stats: executions={stats['execution_count']}, workflows={stats['workflow_count']}")

# 7. Create a new workflow (tests builder save)
new_wf = req("/api/workflows/", method="POST", body={
    "name": "v0.9.0 Test Workflow",
    "description": "Created by automated test",
    "category": "research",
    "nodes": [
        {"node_id": "n1", "type": "llm", "label": "LLM Node", "config": {}, "position_x": 100, "position_y": 100}
    ],
    "edges": [],
    "tags": ["test"]
}, token=token)
print(f"[OK] Create workflow: id={new_wf['id'][:8]}..., category={new_wf.get('category')}")

print("\n[PASS] All API tests passed!")
