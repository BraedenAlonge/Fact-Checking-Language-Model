r"""Start the local Background Checkers web UI.

Choose one mode explicitly:

  --demo     rule-based stand-in model and synthetic documents; free, offline
  --execute  the trained Tinker checkpoint and live web search; every check is paid

    .\.venv\Scripts\python.exe scripts\run_ui.py --demo --open
    .\.venv\Scripts\python.exe scripts\run_ui.py --execute --open
"""

from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from background_checkers.model import DEFAULT_CHECKPOINT
from background_checkers.webui import demo_settings, live_settings, serve


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true", help="Free offline demo with rule-based verdicts.")
    mode.add_argument("--execute", action="store_true", help="Allow paid Tinker and live web-search calls.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--checkpoint", default=DEFAULT_CHECKPOINT)
    parser.add_argument("--max-claims", type=int, default=8)
    parser.add_argument("--open", action="store_true", help="Open the page in the default browser.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "prototype_outputs")
    args = parser.parse_args()

    settings = (
        demo_settings(args.output_dir, args.max_claims) if args.demo
        else live_settings(args.output_dir, args.checkpoint, args.max_claims)
    )

    def ready(url: str) -> None:
        print(f"Background Checkers UI ({settings.mode} mode) running at {url}")
        if settings.mode == "live":
            print("Each check makes paid Tinker calls and live web searches.")
        print("Press Ctrl+C to stop.", flush=True)
        if args.open:
            webbrowser.open(url)

    server = serve(settings, args.port, ready)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
        server.app.close()


if __name__ == "__main__":
    main()
