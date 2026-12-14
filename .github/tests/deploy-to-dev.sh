#!/bin/bash
# Checks deploy-to-dev.yml outside GitHub: runs its gate, merge and build steps
# against scratch git repositories with a stubbed gh, and its path matcher.
# Usage: .github/tests/deploy-to-dev.sh  (needs git, yq, python3)
# shellcheck disable=SC2164  # scratch directories just created
set -u
WF="${1:-$(dirname "$0")/../workflows/deploy-to-dev.yml}"
WF="$(cd "$(dirname "$WF")" && pwd)/$(basename "$WF")"
D=$(mktemp -d); fail=0
yq -r '.jobs.deploy-to-dev.steps[] | select(.id == "merge") | .run' "$WF" > "$D/merge.sh"
yq -r '.jobs.deploy-to-dev.steps[] | select(.id == "gate") | .run' "$WF" > "$D/gate.sh"
# touches() and its python, pulled out of the run step
yq -r '.jobs.deploy-to-dev.steps[] | select(.id == "run") | .run' "$WF" | awk '/^touches\(\)/{p=1} p{print} p&&/^}$/{exit}' > "$D/touches.sh"
check() { if [ "$1" = "$2" ]; then echo "PASS $3"; else echo "FAIL $3: got '$1' want '$2'"; fail=1; fi; }
setup() {
  rm -rf "$D/o" "$D/w"; git init -q -b main "$D/o"; cd "$D/o"; git config user.email t@t; git config user.name t; git config core.hooksPath /dev/null
  echo base > a; git add a; git commit -qm base; git branch develop
  git checkout -q -b feat; echo f > f; git add f; git commit -qm feat
  git checkout -q develop; echo d > d; git add d; git commit -qm dev
  git clone -q -b develop "$D/o" "$D/w"; cd "$D/w"; git config user.email t@t; git config user.name t; git config core.hooksPath .git/hooks
  git -C "$D/o" checkout -q main
}
merge() { : > "$D/out"; rm -f "$D/c.md"; (cd "$D/w" && HEAD_SHA=$(git -C "$D/o" rev-parse "${FEAT:-feat}") BRANCH=feat BASE=main GITHUB_OUTPUT="$D/out" RUNNER_TEMP="$D" bash -e "$D/merge.sh" >/dev/null 2>&1); grep '^result=' "$D/out" | cut -d= -f2; }
setup; check "$(merge)" merged "new branch merges"
check "$(git -C "$D/o" rev-parse develop^2)" "$(git -C "$D/o" rev-parse feat)" "develop pushed with a --no-ff merge commit"
check "$(git -C "$D/o" rev-parse develop^1)" "$(grep '^before=' "$D/out" | cut -d= -f2)" "HEAD^ is the previous develop"
check "$(merge)" present "relabel of a merged commit is a retry"
setup; (cd "$D/o"; git checkout -q feat; echo x > d; git add d; git commit -qm c; git checkout -q main); check "$(merge)" conflict "conflict detected"
grep -q '^- `d`$' "$D/comment.md" && echo "PASS conflict comment lists the file" || { echo "FAIL conflict comment"; cat "$D/comment.md"; fail=1; }
check "$(git -C "$D/o" rev-parse develop)" "$(git -C "$D/w" rev-parse origin/develop)" "conflict pushes nothing"
setup; (cd "$D/o"; git checkout -q feat; mkdir -p .github/workflows; echo x > .github/workflows/x.yml; git add .; git commit -qm wf; git checkout -q main); before=$(git -C "$D/o" rev-parse develop)
check "$(merge)" workflows "workflow change refused"; check "$(git -C "$D/o" rev-parse develop)" "$before" "workflow change pushes nothing"
grep -q 'this PR changes' "$D/comment.md" && echo "PASS own workflow change named as the PR's" || { echo "FAIL own workflow comment"; fail=1; }
# A code-only branch cut from main, while develop lacks a workflow main has.
setup; (cd "$D/o"; mkdir -p .github/workflows; echo x > .github/workflows/new.yml; git add .; git commit -qm wf-on-main; git checkout -q -b feat2; echo c > code; git add code; git commit -qm code; git checkout -q main)
check "$(FEAT=feat2 merge)" workflows "inherited workflow change refused"
grep -q 'is behind `main`' "$D/comment.md" && echo "PASS inherited workflow change says develop is behind" || { echo "FAIL inherited comment"; cat "$D/comment.md"; fail=1; }
# develop reset to an ancestor between fetch and push: the lease refuses, the
# retry merges onto the reset develop, and the dropped commit stays dropped.
setup; (cd "$D/w"; mkdir -p .git/hooks; cat > .git/hooks/post-merge <<'H'
#!/bin/bash
d=$(git config remote.origin.url); if [ ! -f "$d/.reset" ]; then touch "$d/.reset"; git -C "$d" branch -qf develop develop^; fi
H
chmod +x .git/hooks/post-merge)
check "$(merge)" merged "push after a develop reset retried"
git -C "$D/o" log --format=%s develop | grep -qx dev && { echo "FAIL reset commit came back"; fail=1; } || echo "PASS reset commit stays dropped"
# develop moves between fetch and push: simulate with a pre-push hook that advances origin once
setup; (cd "$D/w"; mkdir -p .git/hooks; cat > .git/hooks/pre-push <<'H'
#!/bin/bash
d=$(git config remote.origin.url); if [ ! -f "$d/.moved" ]; then touch "$d/.moved"; git -C "$d" checkout -q develop; echo r > "$d/r"; git -C "$d" add r; git -C "$d" commit -qm race; git -C "$d" checkout -q main; exit 1; fi
H
chmod +x .git/hooks/pre-push)
check "$(merge)" merged "push race retried"; git -C "$D/o" log --format=%s develop | grep -q race && echo "PASS race commit kept" || { echo "FAIL race commit lost"; fail=1; }
# gate
gate() { : > "$D/out"; HEAD_REPO=$1 GITHUB_REPOSITORY=o/r SENDER=$2 SENDER_TYPE=$3 GITHUB_OUTPUT="$D/out" RUNNER_TEMP="$D" PATH="$D/bin:$PATH" bash -e "$D/gate.sh" >/dev/null 2>&1; grep '^ok=' "$D/out" | cut -d= -f2; }
mkdir -p "$D/bin"; printf '#!/bin/bash\necho "${PERM:-write}"\n' > "$D/bin/gh"; chmod +x "$D/bin/gh"
check "$(gate o/r alice User)" true "write user from same repo passes"
check "$(gate fork/r alice User)" false "fork refused"
check "$(gate o/r devin-ai-integration[bot] Bot)" false "bot refused"
check "$(PERM=triage gate o/r bob User)" false "triage refused"
check "$(PERM="read" gate o/r bob User)" false "read refused"
# path matcher
pt() { printf '%s\n' $1 > "$D/paths"; printf '%s\n' $2 > "$D/ch"; (export RESULT=merged RUNNER_TEMP="$D"; yq() { cat "$D/paths"; }; source "$D/touches.sh"; cp "$D/ch" "$D/changed.txt"; touches x && echo yes || echo no); }
check "$(pt '**.go Dockerfile' 'cmd/a/b.go')" yes "** glob matches nested go"
check "$(pt '**.go Dockerfile' 'README.md')" no "unrelated file skipped"
check "$(pt 'Dockerfile' 'sub/Dockerfile')" no "root-only pattern"
check "$(pt 'envoy/** config/**' 'envoy/x/y.yaml')" yes "dir/** matches deep"
check "$(pt 'src/** !src/docs/**' 'src/docs/a.md')" no "negation excludes"
check "$(pt 'src/** !src/docs/**' 'src/docs/a.md src/main.rs')" yes "negation keeps others"
check "$(pt '' 'anything')" yes "no paths means always"

# Build step, with gh stubbed.
yq -r '.jobs.deploy-to-dev.steps[] | select(.id == "run") | .run' "$WF" > "$D/run.sh"
rm -rf "${D:?}/bin" "${D:?}/w"; mkdir -p "$D/bin" "$D/w/.github/workflows"; cd "$D/w"; git init -q; git config core.hooksPath /dev/null; git config user.email t@t; git config user.name t
printf 'on:\n  push:\n    paths: ["src/**"]\n' > .github/workflows/a.yml
printf 'on:\n  push:\n    branches: [develop]\n' > .github/workflows/c.yml
echo x > README; git add .; git commit -qm base; B=$(git rev-parse HEAD)
mkdir src; echo y > src/m.go; git add .; git commit -qm change; S=$(git rev-parse HEAD)
printf '#!/bin/bash\nexit 0\n' > "$D/bin/sleep"
cat > "$D/bin/gh" <<G
#!/bin/bash
echo "\$*" >> "$D/calls"
case "\$*" in
  "run list --workflow "*" --limit 1 "*) echo 100 ;;
  "workflow run "*) exit 0 ;;
  "run list --workflow "*"databaseId > "*) echo "101 $S" ;;
  "run view 101 "*) echo "completed \${C101:-success}" ;;
  "run view 201 "*) echo "completed success" ;;
  "api repos/o/r/actions/runs/101 "*) echo 2026-01-01T00:00:00Z ;;
  "api repos/o/r/actions/workflows/b.yml/runs"*) echo "\${DOWN-201}" ;;
  "api repos/o/r/compare/"*) echo ahead ;;
  *) echo "unexpected: \$*" >&2; exit 1 ;;
esac
G
chmod +x "$D/bin/"*
run() { rm -f "$D/out" "$D/calls" "$D/comment.md"; (PATH="$D/bin:$PATH" GITHUB_REPOSITORY=o/r GITHUB_OUTPUT="$D/out" RUNNER_TEMP="$D" RESULT=${RESULT:-merged} BEFORE=$B SHA=$S BRANCH=feat HEAD_SHA=$S RUN_URL=u DEV_WORKFLOWS="$1" bash -e "$D/run.sh" >/dev/null 2>"$D/err"); grep '^ok=' "$D/out" | cut -d= -f2; }
check "$(run 'a.yml > b.yml')" true "dispatch + follow downstream succeeds"
grep -q '`b.yml` | \[201\]' "$D/comment.md" && echo "PASS downstream row" || { echo "FAIL downstream row"; cat "$D/comment.md"; fail=1; }
echo 'raise SystemExit("planted re.py ran")' > re.py
run 'a.yml > b.yml' > /dev/null
grep -q 'workflow run a.yml' "$D/calls" && echo "PASS a re.py in the merged tree is not imported" || { echo "FAIL planted re.py ran"; fail=1; }
rm -f re.py
check "$(C101=failure run 'a.yml > b.yml')" false "upstream failure fails"
check "$(DOWN='' run 'a.yml > b.yml')" false "missing downstream fails closed"
printf 'on:\n  push:\n    paths: ["docs/**"]\n' > .github/workflows/a.yml
check "$(run 'a.yml')" true "untouched paths: skipped, not a failure"
grep -q 'skipped' "$D/comment.md" && ! grep -q 'workflow run' "$D/calls" && echo "PASS skipped workflow not dispatched" || { echo "FAIL skip"; fail=1; }
check "$(RESULT=present run 'a.yml')" true "relabel retry dispatches even untouched"
grep -q 'workflow run a.yml' "$D/calls" && echo "PASS retry dispatched" || { echo "FAIL retry"; fail=1; }
check "$(run '
  c.yml
')" true "blank lines and indentation tolerated"
check "$(run 'c.yml -f job=all')" true "dispatch inputs"
grep -q 'workflow run c.yml --ref develop -f job=all' "$D/calls" && echo "PASS dispatch inputs passed" || { echo "FAIL dispatch inputs"; cat "$D/calls"; fail=1; }
# A move out of a watched path counts as a change there (--no-renames).
printf 'on:\n  push:\n    paths: ["src/**"]\n' > .github/workflows/a.yml; git add .; git commit -qm paths; B=$(git rev-parse HEAD)
mkdir -p archive; git mv src/m.go archive/m.go; git commit -qm move; S=$(git rev-parse HEAD)
check "$(run 'a.yml')" true "move out of a watched path"
grep -q 'workflow run a.yml' "$D/calls" && echo "PASS move out of a watched path dispatches" || { echo "FAIL move not dispatched"; fail=1; }
rm -rf "$D"
[ "$fail" = 0 ] && echo "All checks passed." || { echo "Some checks FAILED."; exit 1; }
