import asyncio, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import logging
logging.basicConfig(level=logging.INFO)

async def test_auto_connect():
    from src.server import main as gateway_main, get_enabled_servers
    
    servers = get_enabled_servers()
    print(f"Found {len(servers)} servers configured in registry\n")
    
    # Start the gateway but don't really run the MCP server
    # Instead, test what happens in main()
    import src.server as gw
    
    # Call the auto-connect logic directly
    for s in servers:
        print(f"Connecting {s['name']}...", end=" ", flush=True)
        try:
            tools = await gw.start_server(s["name"], s["image"])
            print(f"OK ({len(tools)} tools)")
        except Exception as e:
            print(f"FAILED: {e}")
    
    total = len(gw._server_sessions)
    print(f"\nConnected {total}/{len(servers)} servers")
    
    # Cleanup
    for name in list(gw._server_sessions.keys()):
        await gw.stop_server(name)
    print("All servers disconnected")

asyncio.run(test_auto_connect())
