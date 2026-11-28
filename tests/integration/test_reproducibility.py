"""V10 on this machine: two clean copies, different directories and environments."""
import subprocess
import sys
import hashlib

from helpers import PILOT_PAGE, REPO


def test_two_clean_builds_are_identical():
    r = subprocess.run([sys.executable, str(REPO / "tools" / "check_reproducible.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "reproducible" in r.stdout
    published = hashlib.sha256((REPO / PILOT_PAGE).read_bytes()).hexdigest()
    assert published in r.stdout
