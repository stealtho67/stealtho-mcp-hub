import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import logging
logging.basicConfig(level=logging.INFO)

async def test():
    from src.server import start_server, stop_server, get_enabled_servers
    
    servers = get_enabled_servers()
    print(f"Testing gateway connection to {servers[0]['name']}...")
    
    try:
        tools = await start_server(servers[0]["name"], servers[0]["image"])
        print(f"SUCCESS: Connected to {servers[0]['name']}")
        print(f"Tools ({len(tools)}):")
        for t in tools:
            print(f"  - {t['name']}: {t['description']}")
        await stop_server(servers[0]["name"])
        print("\nDisconnected cleanly")
    except Exception as e:
        print(f"FAILED: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test())
