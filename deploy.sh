#!/usr/bin/env bash
# Local rehearsal only. Never write the system manifest or run a device command.
set -euo pipefail
[[ $# == 2 && $1 == --lab && $2 =~ ^[0-9a-f]{40}$ ]] || exit 64
cd "$(dirname "$0")"
[[ $(git rev-parse --verify HEAD) == "$2" && -z $(git status --porcelain) ]] || exit 65
umask 077
root=$(mktemp -d /tmp/android-ops-lab.XXXXXXXX)
trap 'rm -rf -- "$root"' EXIT
git archive "$2" -- ansible gway_android_ops tests/catalog.json tests/catalog_probe.py | tar -x -C "$root"
cd "$root"
printf '[defaults]\n' > "$root/ansible.cfg"
export ANSIBLE_NOCOLOR=1 ANSIBLE_CONFIG="$root/ansible.cfg"
args=(-i localhost, -c local -e "lab=$root" -e "revision=$2" -e "ansible_python_interpreter=$(command -v python3)")
run() { ansible-playbook "${args[@]}" "$@"; }
run --syntax-check ansible/install.yml
run --syntax-check ansible/rollback.yml
mkdir "$root/providers"
printf '%s\n' '{"fixture":"prior"}' > providers/android.json
cp providers/android.json prior
run ansible/install.yml
run ansible/install.yml | tee recap
grep -Eq 'localhost .*changed=0 .*failed=0' recap
python3 -I -B - "$2" <<'PY'
import json, pathlib, subprocess, sys
path = pathlib.Path("providers/android.json")
manifest = json.loads(path.read_text())
assert manifest["source_id"] == "android" and manifest["revision"] == sys.argv[1]
assert manifest["executable"] == str(pathlib.Path(sys.executable).resolve())
result = json.loads(subprocess.check_output(manifest["argv"], timeout=5))
assert result == json.loads(pathlib.Path("tests/catalog.json").read_text())
print("verified lab manifest", manifest["revision"], len(result))
PY
run ansible/rollback.yml
cmp prior providers/android.json
echo "rollback verified $2"
