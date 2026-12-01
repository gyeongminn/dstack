"""Run the dstack eval suite with its plugin dependencies loaded.

Usage: python tools/run_evals.py [claude plugin eval options...]
  e.g. python tools/run_evals.py --case 'routing-*' --runs 3 --ablation none

`claude plugin eval` loads only plugins under the directory it runs against, and dstack
does not load at all without its dependencies (korean-prose, easy-hwp). This script stages
plugins/dstack, plugins/korean-prose, and the installed easy-hwp side by side in a temp
folder, copies evals/dstack/ there with each case pointed at all three, runs the eval, and
writes the results to evals/dstack/results/<timestamp>/.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "dstack"
PLUGINS_LINE = 'plugins: ["../../dstack", "../../korean-prose", "../../easy-hwp"]\n'


def installed_easy_hwp() -> Path:
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    versions = sorted(
        (config / "plugins" / "cache" / "easy-hwp" / "easy-hwp").glob("*/.claude-plugin/plugin.json"),
        key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r"[.-]", p.parent.parent.name)],
    )
    if not versions:
        sys.exit("run_evals: easy-hwp is not installed; run `claude plugin install easy-hwp@easy-hwp`")
    return versions[-1].parent.parent


def stage(dest: Path) -> None:
    shutil.copytree(ROOT / "plugins" / "dstack", dest / "dstack")
    shutil.copytree(ROOT / "plugins" / "korean-prose", dest / "korean-prose")
    shutil.copytree(installed_easy_hwp(), dest / "easy-hwp")
    shutil.copytree(CASES, dest / "evals", ignore=shutil.ignore_patterns("results"))
    for prompt in (dest / "evals").glob("*/prompt.md"):
        text = prompt.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\nplugins:" in text:
            sys.exit(f"run_evals: {prompt.parent.name}/prompt.md needs frontmatter and no plugins: key")
        prompt.write_text("---\n" + PLUGINS_LINE + text[4:], encoding="utf-8")


def main() -> None:
    out = CASES / "results" / time.strftime("%Y-%m-%dT%H-%M-%S")
    with tempfile.TemporaryDirectory(prefix="dstack-evals-") as tmp:
        dest = Path(tmp)
        stage(dest)
        claude = shutil.which("claude") or sys.exit("run_evals: `claude` is not on PATH")
        # --scaffold runs each case's fixture.sh; they are ours, reviewed with the cases.
        cmd = [claude, "plugin", "eval", str(dest), "--trust-plugin", "--no-publish", "--scaffold",
               "--output-dir", str(out), *sys.argv[1:]]
        code = subprocess.run(cmd).returncode
    print(f"run_evals: results in {out}")
    sys.exit(code)


if __name__ == "__main__":
    main()
