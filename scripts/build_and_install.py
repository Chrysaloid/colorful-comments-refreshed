r"""
Builds this fork into a .vsix and installs it into VSCode, on Windows (or anywhere `npm run compile`
does not work: it needs a POSIX shell and a `python3` with pyyaml).

	python scripts/build_and_install.py

* Steps

1. Regenerates package.json, src/languageConfig.ts and implemented_languages.md from package.yaml and
   src/parser/data/languageConfig.yaml, with this Python (it needs pyyaml).
2. `vsce package` into vsix/; vsce runs `vscode:prepublish` itself, which compiles with tsc.
3. `code --install-extension --force` with that .vsix.

Then run "Developer: Reload Window" in each open VSCode window to load the new build.

* Before the first run

`npm ci` in the repository, and vsce on PATH (`npm i -g @vscode/vsce`).
"""

import json
import shutil
import subprocess
import sys

from my_libs.patched_path import Path

REPOSITORY = Path(__file__).resolve().parent.parent
GENERATORS = [
	["scripts/convert_packages_yaml.py", "package.yaml", "package.json"],
	["scripts/gen_ts_language_config.py"],
	["scripts/gen_implemented_languages.py", "package.yaml", "implemented_languages.md"],
]

def run(command: list[str]) -> None:
	r"""Runs a command in the repository; exits with its exit code when it fails."""
	print(f"> {' '.join(command)}", flush=True)
	completed = subprocess.run(command, cwd=REPOSITORY)
	if completed.returncode != 0:
		print(f"Failed with exit code {completed.returncode}", file=sys.stderr)
		sys.exit(completed.returncode)

def find_program(name: str) -> str:
	r"""The full path of a program on PATH (vsce and code are .cmd files, which subprocess finds only by path)."""
	path = shutil.which(name)
	if path is None:
		print(f"{name} is not on PATH", file=sys.stderr)
		sys.exit(1)
	return path

def main() -> None:
	for generator in GENERATORS:
		run([sys.executable, *generator])
	package = json.loads((REPOSITORY / "package.json").read_text())
	vsix = Path("vsix") / f"{package['name']}-{package['version']}.vsix"
	(REPOSITORY / "vsix").mkdir(exist_ok=True)
	run([find_program("vsce"), "package", "--out", str(vsix)])
	run([find_program("code"), "--install-extension", str(vsix), "--force"])
	print(f"Installed {package['publisher']}.{package['name']} {package['version']}: reload the VSCode windows to use it")

if __name__ == "__main__":
	main()
