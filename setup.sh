#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=$PWD
python=${PYTHON:-python3}
"$python" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else "Use Python 3.11 or later. Production used 3.12.")'
if [ -e keep-warm ]; then
    echo "keep-warm already exists. Start in a clean directory to protect your work." >&2
    exit 1
fi
git clone https://github.com/awesomeguy2323/keep-warm.git keep-warm
cd keep-warm
git rev-parse HEAD > ../toolkit-revision.txt
"$python" ../prepare_toolkit.py
for folder in src tools audio; do
    mkdir -p "$folder"
    cp -R "$root/$folder/." "$folder/"
done
mkdir -p build/b2 build/c1 build/c2 renders/b1 renders/b2 renders/c1 renders/c2 output
"$python" -m venv .venv
.venv/bin/python -m pip install -r ../requirements.txt
cat <<'END'
Next, run these from the public repository:
  cd keep-warm
  . .venv/bin/activate
  (cd audio && python fetch.py)
  blender -b --factory-startup --python-exit-code 1 -P src/chick.py
The sample download is optional until sound work. See ../docs/HOW_TO.md for the ten steps.
END
