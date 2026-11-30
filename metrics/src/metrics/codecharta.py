from __future__ import annotations

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlencode, urlsplit
import webbrowser

REPO_ROOT = Path(__file__).resolve().parents[3]
CODECHARTA_DIR = REPO_ROOT / "metrics" / "codecharta"
ORIGINAL_MAP = CODECHARTA_DIR / "export-original" / "griefprevention.cc.json.gz"
REENGINEERED_MAP = CODECHARTA_DIR / "export-reengineered" / "griefprevention.cc.json.gz"
ORIGINAL_COMMIT = "dfb0003"

EXCLUDE_PATTERNS = [
    r"designite/.*",
    r"emerge/.*",
    r"e2e/.*",
    r"metrics/.*",
    r"target/.*",
    r"\.github/.*",
    r"\.mvn/.*",
    r"\.idea/.*",
    r"DesigniteJava\.jar",
    r"mvnw.*",
    r".*\.png",
    r"LICENSE\.txt",
    r"README\.md",
    r"AGENTS\.md",
    r"CONTRIBUTING\.md",
    r"appveyor\.yml",
    r"jitpack\.yml",
    r"\.editorconfig",
    r"\.gitattributes",
    r"\.gitignore",
]

_FIND_BROWSER_BUNDLE_JS = (
    "const fs=require('fs'),p=require('path');"
    "for(const d of process.env.PATH.split(p.delimiter)){"
    "for(const c of [p.join(d,'..','codecharta-visualization','dist','bundler','browser'),"
    "p.join(d,'codecharta-visualization')]){"
    "if(!fs.existsSync(c))continue;"
    "const r=fs.realpathSync(c);"
    "const out=fs.statSync(r).isDirectory()?r:p.join(p.dirname(r),'dist','bundler','browser');"
    "if(fs.existsSync(p.join(out,'index.html'))){console.log(out);process.exit(0);}"
    "}}process.exit(1);"
)


def _resolve_ccsh() -> list[str]:
    if shutil.which("ccsh"):
        return ["ccsh"]
    if shutil.which("npx"):
        return ["npx", "-y", "codecharta-analysis"]
    raise RuntimeError("Neither 'ccsh' nor 'npx' found on PATH.")


def _resolve_browser_bundle() -> Path:
    binary = shutil.which("codecharta-visualization")
    if binary:
        candidate = Path(binary).resolve().parent / "dist" / "bundler" / "browser"
        if (candidate / "index.html").is_file():
            return candidate
    if not shutil.which("npx"):
        raise RuntimeError("Neither 'codecharta-visualization' nor 'npx' found on PATH.")
    out = subprocess.check_output(
        [
            "npx",
            "-y",
            "--package=codecharta-visualization",
            "--",
            "node",
            "-e",
            _FIND_BROWSER_BUNDLE_JS,
        ],
        cwd=REPO_ROOT,
        text=True,
    ).strip()
    bundle = Path(out)
    if not (bundle / "index.html").is_file():
        raise RuntimeError(f"CodeCharta browser bundle not found at: {bundle}")
    return bundle


def create_report(output_path: Path, commit: str | None = None) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        *_resolve_ccsh(),
        "analyse",
        "-p",
        "-e",
        ",".join(EXCLUDE_PATTERNS),
        "-o",
        str(output_path),
    ]
    if commit:
        cmd.append(f"--commit={commit}")
    cmd.append(str(REPO_ROOT))

    subprocess.run(cmd, check=True, cwd=REPO_ROOT)

    if commit:
        short_hash = subprocess.check_output(
            ["git", "rev-parse", "--short", commit],
            cwd=REPO_ROOT,
            text=True,
        ).strip()
        prefixed = output_path.with_name(f"{short_hash}.{output_path.name}")
        if prefixed.exists():
            prefixed.replace(output_path)

    return output_path


def _make_handler(browser_dir: Path, maps: dict[str, Path]) -> type[SimpleHTTPRequestHandler]:
    class CodeChartaHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(browser_dir), **kwargs)

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path in maps:
                data = maps[path].read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)
                return
            super().do_GET()

        def log_message(self, format: str, *args) -> None:
            return

    return CodeChartaHandler


def open_visualization(port: int = 0, no_browser: bool = False) -> None:
    browser_dir = _resolve_browser_bundle()
    maps: dict[str, Path] = {}
    if ORIGINAL_MAP.is_file():
        maps["/maps/original.cc.json.gz"] = ORIGINAL_MAP
    if REENGINEERED_MAP.is_file():
        maps["/maps/reengineered.cc.json.gz"] = REENGINEERED_MAP

    handler = _make_handler(browser_dir, maps)
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    actual_port = server.server_address[1]
    query = urlencode([("file", route) for route in maps])
    url = f"http://127.0.0.1:{actual_port}/" + (f"?{query}" if query else "")

    print(f"Serving CodeCharta at: {url}")
    for route, file_path in maps.items():
        print(f"  {route} -> {file_path}")
    print("Press Ctrl+C to stop.")

    if not no_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Generate and view CodeCharta 3D code maps for GriefPrevention."
    )
    parser.add_argument(
        "--original",
        action="store_true",
        help=f"Write baseline map to export-original (defaults to commit {ORIGINAL_COMMIT}).",
    )
    parser.add_argument(
        "--commit",
        help="Git ref to analyse (commit, tag, or branch).",
    )
    parser.add_argument(
        "--open",
        "--start",
        dest="open",
        action="store_true",
        help="Serve CodeCharta in browser with maps preloaded after generating.",
    )
    parser.add_argument(
        "--view-only",
        action="store_true",
        help="Serve CodeCharta in browser without regenerating maps.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=0,
        help="Local HTTP port for CodeCharta viewer (default: random free port).",
    )
    args = parser.parse_args(argv)

    if not args.view_only:
        output_path = ORIGINAL_MAP if args.original else REENGINEERED_MAP
        commit = args.commit if args.commit else (ORIGINAL_COMMIT if args.original else None)
        generated = create_report(output_path, commit=commit)
        print(f"\nCodeCharta map written to: {generated}")

    if args.open or args.view_only:
        open_visualization(port=args.port)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
