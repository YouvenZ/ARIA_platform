import urllib.request, json

def req(path, method='GET', body=None, token=None):
    h = {'Content-Type': 'application/json'}
    if token: h['Authorization'] = f'Bearer {token}'
    d = json.dumps(body).encode() if body else None
    r = urllib.request.urlopen(
        urllib.request.Request('http://localhost:8000' + path, data=d, headers=h, method=method)
    )
    return json.loads(r.read())

token = req('/api/auth/login', 'POST', {'email': 'demo@aria.health', 'password': 'password123'})['access_token']
wfs = req('/api/workflows/', token=token)
sepsis = [w for w in wfs if 'sepsis' in w['name'].lower() or 'parallel' in w['name'].lower()]
wf = sepsis[0] if sepsis else wfs[0]
print('Running:', wf['name'])
ex = req('/api/executions/', 'POST', {'workflow_id': wf['id'], 'inputs': {}}, token)
print('Status:', ex['status'])
nr = ex.get('outputs', {}).get('node_results', {})
for k, v in list(nr.items())[:5]:
    node_type = v.get('type', '?')
    provider = v.get('provider', 'N/A')
    output_preview = str(v.get('output', ''))[:60] if 'output' in v else ''
    print(f'  node={k} type={node_type} provider={provider}')
    if output_preview:
        print(f'    output: {output_preview}...')
