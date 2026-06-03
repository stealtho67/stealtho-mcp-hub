import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from src.server import get_enabled_servers
servers = get_enabled_servers()
print(f"Enabled servers: {len(servers)}")
for s in servers:
    print(f'  - {s["name"]} ({len(s["tools"])} tools) - image: {s["image"]}')
