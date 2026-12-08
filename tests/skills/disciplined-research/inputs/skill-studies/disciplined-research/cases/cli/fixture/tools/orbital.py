import argparse
import json

parser = argparse.ArgumentParser(prog="orbital")
parser.add_argument("--version", action="version", version="orbital 2.3.0")
commands = parser.add_subparsers(dest="command", required=True)
inspect = commands.add_parser("inspect", help="Report the proposed release state")
inspect.add_argument("--format", choices=["text", "json"], default="text")
args = parser.parse_args()
print(json.dumps({"state": "ready"}) if args.format == "json" else "ready")
