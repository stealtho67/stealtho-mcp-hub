import asyncio, sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import logging
logging.basicConfig(level=logging.WARNING)

async def test_all():
    from src.server import start_server, stop_server, get_enabled_servers
    
    servers = get_enabled_servers()
    print(f"Found {len(servers)} enabled servers\n")
    
    results = []
    for s in servers:
        print(f"Connecting to {s['name']}...", end=" ", flush=True)
        try:
            tools = await start_server(s["name"], s["image"])
            print(f"OK ({len(tools)} tools)")
            results.append(f"{s['name']}: {len(tools)} tools - OK")
        except Exception as e:
            print(f"FAILED: {e}")
            results.append(f"{s['name']}: FAILED - {e}")
    
    print(f"\n{'='*50}")
    print("RESULTS:")
    for r in results:
        print(f"  {r}")
    
    # List all active tools
    print(f"\n{'='*50}")
    print("All active tools:")
    from src.server import _server_sessions
    for name, session in _server_sessions.items():
        try:
            result = await session.list_tools()
            for t in result.tools:
                print(f"  [{name}] {t.name}")
        except:
            print(f"  [{name}] ERROR listing tools")
    
    # Cleanup
    print(f"\n{'='*50}")
    print("Stopping all servers...")
    names = list(_server_sessions.keys())
    for name in names:
        await stop_server(name)
    print(f"Stopped {len(names)} servers")

asyncio.run(test_all())
