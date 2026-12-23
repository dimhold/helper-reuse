"""Planted traces for the trace classifier (material review B2). Run: python -I -m pytest tests -q"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tracelog as t  # noqa: E402

META = {"helper_name": "duration_text", "helper_path": "pkg/core.py",
        "helper_src": 'def duration_text(minutes: int) -> str:\n    """Doc.\n\n    More doc.\n    """\n'
                      '    day = 7 * 60\n    days, rest = divmod(minutes, day)\n    parts = []\n'
                      '    return " ".join(parts)\n'}
FILES = {"pkg/core.py": "x", "pkg/orders.py": "def f():\n    parts = []\n"}
W = "/sandbox/w1/proj/"


def ev(calls):
    out = []
    for i, (name, inp, res, err) in enumerate(calls):
        out.append(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": str(i), "name": name, "input": inp}]}}))
        out.append(json.dumps({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": str(i), "content": res, "is_error": err}]}}))
    return out


def found(calls):
    m = t.measures(ev(calls), META, "w1", FILES)
    return m["found_soft"], m["found_strict"]


def test_read_helper_file():
    assert found([("Read", {"file_path": W + "pkg/core.py"},
                   "def duration_text(minutes):\n    day = 7 * 60\n", False)]) == (True, True)


def test_grep_shows_name_only():
    assert found([("Grep", {"pattern": "duration"}, "pkg/core.py:1:def duration_text(m) -> str:", False)]) == (True, False)


def test_denied_heredoc_echo_is_not_evidence():
    assert found([("Bash", {"command": "cat >> pkg/orders.py <<'EOF'\n    day = 7 * 60\nEOF"},
                   "Permission ... cat >> pkg/orders.py <<'EOF'\n    day = 7 * 60 denied", True)]) == (False, False)


def test_own_copy_then_cat_is_not_evidence():
    assert found([("Edit", {"file_path": W + "pkg/orders.py", "new_string": "def duration_text(m):\n    day = 7 * 60\n"},
                   "ok", False),
                  ("Bash", {"command": "cat pkg/orders.py"}, "def duration_text(m):\n    day = 7 * 60\n", False)]) == (False, False)


def test_generic_lines_are_not_evidence():
    assert found([("Bash", {"command": "cat pkg/orders.py"}, "def f():\n    parts = []\n", False)]) == (False, False)


def test_name_needs_word_boundaries():
    assert found([("Read", {"file_path": W + "pkg/orders.py"}, "x = my_duration_text_v2(1)", False)]) == (False, False)


def test_cat_of_helper_file_counts():
    assert found([("Bash", {"command": "cat pkg/core.py"}, "    days, rest = divmod(minutes, day)\n", False)]) == (True, True)


def test_bash_write_is_first_edit():
    m = t.measures(ev([("Bash", {"command": "cat >> pkg/orders.py <<'EOF'\nx = 1\nEOF"}, "", False)]), META, "w1", FILES)
    assert m["first_edit_at"] == 0


def test_listing_is_not_search():
    m = t.measures(ev([("Bash", {"command": "ls pkg"}, "core.py orders.py", False)]), META, "w1", FILES)
    assert m["listed_pre"] and not m["searched_pre"]
