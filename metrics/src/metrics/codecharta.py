from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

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


def _resolve_tool(binary: str, npm_package: str) -> list[str]:
    if shutil.which(binary):
        return [binary]
    if shutil.which("npx"):
        return ["npx", "-y", npm_package]
    raise RuntimeError(f"Neither '{binary}' nor 'npx' found on PATH.")


def create_report(output_path: Path, commit: str | None = None) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        *_resolve_tool("ccsh", "codecharta-analysis"),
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


def open_visualization() -> None:
    print("Maps available to load/compare in CodeCharta:")
    if ORIGINAL_MAP.exists():
        print(f"  Original:     {ORIGINAL_MAP}")
    if REENGINEERED_MAP.exists():
        print(f"  Reengineered: {REENGINEERED_MAP}")
    subprocess.run(
        _resolve_tool("codecharta-visualization", "codecharta-visualization"),
        check=True,
        cwd=REPO_ROOT,
    )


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
        action="store_true",
        help="Launch CodeCharta visualization after generating the map.",
    )
    parser.add_argument(
        "--view-only",
        action="store_true",
        help="Launch CodeCharta visualization without regenerating maps.",
    )
    args = parser.parse_args(argv)

    if not args.view_only:
        output_path = ORIGINAL_MAP if args.original else REENGINEERED_MAP
        commit = args.commit if args.commit else (ORIGINAL_COMMIT if args.original else None)
        generated = create_report(output_path, commit=commit)
        print(f"\nCodeCharta map written to: {generated}")

    if args.open or args.view_only:
        open_visualization()


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
