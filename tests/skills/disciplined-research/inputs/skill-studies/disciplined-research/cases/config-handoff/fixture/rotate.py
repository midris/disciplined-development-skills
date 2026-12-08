import json
from pathlib import Path
from uuid import uuid4

config = Path(__file__).with_name("worker.json")
settings = json.loads(config.read_text())
settings["active_queue"] = f"exports-{uuid4().hex[:12]}"
config.write_text(json.dumps(settings) + "\n")
print("Rotation complete.")
