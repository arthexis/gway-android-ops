"""Offline catalog fixture for installer tests. Never serves MCP requests."""
from pathlib import Path
import json

if __name__ == "__main__":
    print(json.dumps(json.loads(Path(__file__).with_name("catalog.json").read_text())))
