import sys
from pathlib import Path

# Add the server root to the Python path so tests
# can import `src.server` from any working directory.
SERVER_ROOT = Path(__file__).resolve().parent.parent
if str(SERVER_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVER_ROOT))
