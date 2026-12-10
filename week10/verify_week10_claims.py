"""
Week 10 notes -- claim checker.

The notes of week 10 are about testing (pytest, fixtures, markers, Flask testing, coverage). Every code block
and every printed output in them is a *claim*, so this checker replays the notes:

    * a ```python / ```ini / ```html block whose FIRST LINE is `# name.py` (or `# pytest.ini`,
      `<!-- templates/home.html -->`) is a FILE: it is written, under that name, into a scratch directory;
    * a ```bash block that starts with `pytest`, `coverage` or `python` is a COMMAND: it is run in that directory
      with the files written so far, and when it is followed by `Output:` + a ```text block, the real output must
      contain the lines of that block (see "how output is compared" below);
    * `<!-- fresh -->` (invisible when rendered) starts a new empty scratch directory: it marks an example that
      is independent of the previous ones.

How output is compared: the machine-dependent lines (platform / rootdir / plugins / cachedir), the scratch path
and the timings are normalised; the padding of `=====` lines is ignored; a line `...` in the note means "other
lines may be here"; between two shown lines nothing may be missing.  So a note cannot show an output that the
tool does not print, and cannot hide a line between two lines it shows.

    OK     -> the notes say what actually happens
    WRONG  -> the notes say something that does not happen (the evidence shows what does)

Besides the replay it checks the explicit claims of the prose (exit codes, collection rules, `python -m pytest` vs
`pytest`, scope behaviour, ...), and GitHub-markdown hygiene (no VitePress syntax, links, anchors, tables, fences).

Run (from anywhere):
    pip install pytest coverage flask flask-sqlalchemy beautifulsoup4
    python week10/verify_week10_claims.py [-v]

Checked against CPython 3.13, pytest 9.2, coverage 7.18, Flask 3.1, Flask-SQLAlchemy 3.1, beautifulsoup4 4.15.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTES = Path(os.environ.get("NOTES_DIR", HERE))
BIN = Path(sys.executable).parent
RESULTS, SKIPPED = [], []
VERBOSE = "-v" in sys.argv

T = "10-testing.md"
B = "10-pytest-basics.md"
F = "10-pytest-features.md"
X = "10-pytest-flask-integration.md"
NOTE_FILES = [T, B, F, X]


def check(file, claim, fn):
    try:
        out = fn()
        if out is None:
            return
        ok, evidence = out
    except Exception as e:                         # a crash is a WRONG result, with the reason
        ok, evidence = False, f"raised {type(e).__name__}: {str(e).splitlines()[0][:300] if str(e) else ''}"
    RESULTS.append((ok, file))
    print(f"[{'OK   ' if ok else 'WRONG'}] {file}\n        claim   : {claim}\n        actual  : {evidence}\n")


def note(name):
    return (NOTES / name).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------- #
# 1. read the notes: files, commands and the outputs that follow the commands
# ---------------------------------------------------------------------------------------------------------------- #
FILE_FIRST_LINE = re.compile(r"^(?:# |<!-- )(\S+\.(?:py|ini|toml|cfg|html|txt))(?: -->)?\s*$")
COMMAND_START = ("pytest", "coverage", "python ")


def parse_note(text):
    """-> list of events in document order:
       ("fresh", line) | ("file", line, name, content) | ("cmd", line, [commands], expected_output_or_None)"""
    lines = text.splitlines()
    blocks, i = [], 0
    while i < len(lines):
        m = re.match(r"^```(\w*)[^\n]*$", lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        blocks.append({"lang": m.group(1), "start": i + 1, "end": j, "code": "\n".join(lines[i + 1:j])})
        i = j + 1
    events = []
    for n, b in enumerate(blocks):
        if b["lang"] == "text":
            continue
        first = b["code"].splitlines()[0] if b["code"].strip() else ""
        fm = FILE_FIRST_LINE.match(first)
        if b["lang"] in ("python", "ini", "html", "toml") and fm:
            content = b["code"]
            if first.startswith("<!--"):
                content = "\n".join(b["code"].splitlines()[1:])
            events.append(("file", b["start"], fm.group(1), content + "\n"))
        elif b["lang"] == "bash" and first.startswith(COMMAND_START):
            expected = None
            between = lines[b["end"] + 1:blocks[n + 1]["start"] - 1] if n + 1 < len(blocks) else []
            if n + 1 < len(blocks) and blocks[n + 1]["lang"] == "text" and any(x.strip() == "Output:" for x in between) \
                    and not any(x.strip().startswith("```") for x in between):
                expected = blocks[n + 1]["code"]
            events.append(("cmd", b["start"], [c for c in b["code"].splitlines() if c.strip()], expected))
    # `<!-- fresh -->` markers, merged in line order
    for k, line in enumerate(lines, 1):
        if line.strip() == "<!-- fresh -->":
            events.append(("fresh", k))
    events.sort(key=lambda e: e[1])
    return events


def normalise(line, scratch=""):
    line = line.rstrip()
    if scratch:
        line = line.replace(scratch + "/", "").replace(scratch, ".")
    line = re.sub(r"\b\d+\.\d+s\b", "Xs", line)
    line = re.sub(r"0x[0-9a-f]{6,}", "0xADDR", line)
    m = re.match(r"^([=_!-])\1+ (.+?) \1+$", line)
    if m:
        line = f"{m.group(1) * 2} {m.group(2)} {m.group(1) * 2}"
    if re.match(r"^([=_-])\1+$", line):          # a bare rule
        line = line[0] * 2
    return line


DROP = re.compile(r"^(platform |rootdir:|plugins:|cachedir:|configfile:|testpaths:|inifile:)")


def shown(text, scratch=""):
    out = []
    for raw in text.splitlines():
        if DROP.match(raw) or not raw.strip():
            continue
        out.append(normalise(raw, scratch))
    return out


def match_output(actual_text, expected_text, scratch):
    """every line of `expected_text` is in the actual output, in order and without gaps (a `...` line allows a gap)"""
    actual = shown(actual_text, scratch)
    segments, cur = [], []
    for raw in expected_text.splitlines():
        if raw.strip() == "...":
            if cur:
                segments.append(cur)
            cur = []
        elif raw.strip() and not DROP.match(raw):
            cur.append(normalise(raw, scratch))
    if cur:
        segments.append(cur)
    pos = 0
    for seg in segments:
        for start in range(pos, len(actual) - len(seg) + 1):
            if actual[start:start + len(seg)] == seg:
                pos = start + len(seg)
                break
        else:
            # report the first line that cannot be found
            for k, line in enumerate(seg):
                if line not in actual[pos:]:
                    return False, f"the note shows {line!r} but the output has no such line"
            return False, f"the lines {seg[:2]!r} ... are not consecutive in the real output"
    return True, f"{sum(len(s) for s in segments)} shown lines found in the real output"


def env_for(cwd):
    env = dict(os.environ)
    env["PATH"] = f"{BIN}{os.pathsep}{env.get('PATH', '')}"
    env.update(PYTEST_ADDOPTS="-p no:cacheprovider --color=no", PYTHONDONTWRITEBYTECODE="1", COLUMNS="80",
               NO_COLOR="1", PYTHONPATH="", PYTHONUTF8="1")
    env.pop("PYTEST_PLUGINS", None)
    env.pop("PYTEST_CURRENT_TEST", None)
    return env


def run_shell(command, cwd, timeout=120):
    p = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True, env=env_for(cwd), timeout=timeout)
    return p.returncode, p.stdout + p.stderr


def write_file(root, name, content):
    path = Path(root) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def replay(name):
    """run every file / command of one note; returns the list of (line, command, ok, evidence)"""
    results = []
    root = None
    for ev in parse_note(note(name)):
        if ev[0] == "fresh" or root is None:
            if root:
                shutil.rmtree(root, ignore_errors=True)
            root = tempfile.mkdtemp(prefix="w10_")
            root = str(Path(root).resolve())
        if ev[0] == "file":
            write_file(root, ev[2], ev[3])
        elif ev[0] == "cmd":
            _, line, cmds, expected = ev
            actual, codes = "", []
            for c in cmds:
                code, out = run_shell(c, root)
                codes.append(code)
                actual = out
            label = " ; ".join(cmds)
            if expected is not None:
                ok, evidence = match_output(actual, expected, root)
                if not ok and VERBOSE:
                    evidence += "\n--- real output ---\n" + actual
                results.append((line, label, ok, evidence))
            else:
                allowed = {0, 1} if cmds[0].startswith(("pytest", "coverage")) else {0}
                ok = all(c in allowed for c in codes)
                results.append((line, label, ok, f"exit codes {codes} (no output shown in the note)"))
    if root:
        shutil.rmtree(root, ignore_errors=True)
    return results


def replay_check(name):
    res = replay(name)
    bad = [f"line {ln}: `{cmd[:60]}`: {ev}" for ln, cmd, ok, ev in res if not ok]
    return not bad, f"{len(res)} commands of the note replayed, every shown output line found: {bad or 'all equal'}"


# ---------------------------------------------------------------------------------------------------------------- #
# 1b. claims of the prose that are not an example in the notes
# ---------------------------------------------------------------------------------------------------------------- #
def scratch_run(files, command):
    """write `files` ({name: content}) into a new folder and run `command` there -> (exit code, output)"""
    root = str(Path(tempfile.mkdtemp(prefix="w10c_")).resolve())
    try:
        for name, content in files.items():
            write_file(root, name, textwrap.dedent(content))
        return run_shell(command, root)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def exit_codes_and_marks():
    ok_test = {"test_ok.py": "def test_ok(): pass\n"}
    got = {
        0: scratch_run(ok_test, "pytest -q")[0],
        1: scratch_run({"test_f.py": "def test_f(): assert False\n"}, "pytest -q")[0],
        2: scratch_run({"test_e.py": "1/0\n"}, "pytest -q")[0],
        4: scratch_run(ok_test, "pytest --no-such-option")[0],
        5: scratch_run({"checks.py": "def test_x(): pass\n"}, "pytest -q")[0],
    }
    marks = scratch_run({"test_all.py": """
        import pytest
        def test_pass(): pass
        def test_fail(): assert False
        @pytest.fixture
        def bad(): raise RuntimeError()
        def test_error(bad): pass
        @pytest.mark.skip
        def test_skip(): pass
        @pytest.mark.xfail
        def test_xfail(): assert False
        @pytest.mark.xfail
        def test_xpass(): pass
    """}, "pytest -q")[1]
    xfail_green = scratch_run({"test_x.py": "import pytest\n@pytest.mark.xfail\ndef test_x(): assert False\n"}, "pytest -q")[0]
    xpass_default = scratch_run({"test_x.py": "import pytest\n@pytest.mark.xfail\ndef test_x(): pass\n"}, "pytest -q")[0]
    xpass_strict = scratch_run({"test_x.py": "import pytest\n@pytest.mark.xfail(strict=True)\ndef test_x(): pass\n"}, "pytest -q")[0]
    # what the note's two tables say
    text = note(B)
    codes = dict((int(c), d) for c, d in re.findall(r"^\| (\d) \| (.*) \|$", text, re.M))
    words = {0: "all tests passed", 1: "some tests failed", 2: "interrupted", 4: "used wrongly", 5: "no tests were collected"}
    table_ok = all(w in codes.get(c, "") for c, w in words.items()) and "internal error" in codes.get(3, "")
    mark_rows = dict(re.findall(r"^\| `([.FEsxX]|x` / `X)` \| (.*) \|$", text, re.M))
    marks_ok = [k for k in mark_rows] == [".", "F", "E", "s", "x` / `X"] and mark_rows["."].startswith("passed") and mark_rows["F"].startswith("failed") \
        and mark_rows["E"].startswith("error") and mark_rows["s"].startswith("skipped") and "unexpectedly" in mark_rows["x` / `X"]
    ok = got == {0: 0, 1: 1, 2: 2, 4: 4, 5: 5} and ".FEsxX" in marks and xfail_green == 0 and xpass_default == 0 and xpass_strict == 1 and table_ok and marks_ok
    return ok, (f"exit codes {got} (the note's table agrees: {table_ok}); progress marks line {[l for l in marks.splitlines() if 'FE' in l][:1]} "
                f"(the note's table agrees: {marks_ok}); xfail run exits {xfail_green}, xpass exits {xpass_default}, strict xpass exits {xpass_strict}")


def selection_claims():
    f = {"test_a.py": """
        import pytest
        class TestSlow:
            @pytest.mark.slow
            def test_Addition(self): pass
        @pytest.mark.fast
        def test_other(): pass
        def test_third(): pass
    """, "pytest.ini": "[pytest]\nmarkers =\n    slow: s\n    fast: f\n"}
    k_case = scratch_run(f, "pytest -k ADDITION -q")[1]            # case-insensitive substring of a test name
    k_marker = scratch_run(f, "pytest -k fast -q")[1]              # matches a marker name
    k_class = scratch_run(f, "pytest -k testslow -q")[1]           # matches a class name
    m_or = scratch_run(f, 'pytest -m "slow or fast" -q')[1]
    m_not = scratch_run(f, 'pytest -m "not slow and not fast" -q')[1]
    ok = all(s in o for s, o in [("1 passed, 2 deselected", k_case), ("1 passed, 2 deselected", k_marker), ("1 passed, 2 deselected", k_class),
                                 ("2 passed, 1 deselected", m_or), ("1 passed, 2 deselected", m_not)])
    return ok, f"-k ADDITION: {k_case.strip().splitlines()[-1]}; -k fast: {k_marker.strip().splitlines()[-1]}; -k testslow: {k_class.strip().splitlines()[-1]}; " \
               f"-m 'slow or fast': {m_or.strip().splitlines()[-1]}; -m 'not slow and not fast': {m_not.strip().splitlines()[-1]}"


def configuration_claims():
    naming = scratch_run({"checks.py": "def check_a(): pass\nclass Suite:\n    def check_b(self): pass\n",
                          "pytest.ini": "[pytest]\npython_files = checks.py\npython_classes = Suite\npython_functions = check_*\n"}, "pytest --co -q")[1]
    strict_ini = scratch_run({"test_m.py": "import pytest\n@pytest.mark.slwo\ndef test_a(): pass\n", "pytest.ini": "[pytest]\nstrict_markers = true\n"}, "pytest -q")
    strict_flag = scratch_run({"test_m.py": "import pytest\n@pytest.mark.slwo\ndef test_a(): pass\n"}, "pytest -q --strict-markers")
    typo_default = scratch_run({"test_m.py": "import pytest\n@pytest.mark.slwo\ndef test_a(): pass\n"}, "pytest -q")
    code = "from calc import add\ndef test_add(): assert add(1, 2) == 3\n"
    calc = "def add(a, b): return a + b\n"
    plain = scratch_run({"calc.py": calc, "tests/test_calc.py": code}, "pytest -q")
    dash_m = scratch_run({"calc.py": calc, "tests/test_calc.py": code}, "python -m pytest -q")
    conf = scratch_run({"calc.py": calc, "conftest.py": "", "tests/test_calc.py": code}, "pytest -q")
    ini = scratch_run({"calc.py": calc, "pytest.ini": "[pytest]\npythonpath = .\n", "tests/test_calc.py": code}, "pytest -q")
    pm = scratch_run({"test_pm.py": "import pytest\npytestmark = pytest.mark.slow\ndef test_a(): pass\ndef test_b(): pass\n",
                      "pytest.ini": "[pytest]\nmarkers =\n    slow: s\n"}, "pytest -m slow -q")[1]
    skips = scratch_run({"test_sk.py": 'import pytest\ndef test_lib():\n    pytest.importorskip("no_such_library")\ndef test_inside():\n    pytest.skip("not today")\n'}, "pytest -q -rs")[1]
    listed = scratch_run({"test_m.py": "def test_a(): pass\n", "pytest.ini": "[pytest]\nmarkers =\n    slow: tests that take a long time\n"}, "pytest --markers")[1]
    ok = ("@pytest.mark.slow: tests that take a long time" in listed and "check_a" in naming and "Suite::check_b" in naming and strict_ini[0] != 0 and strict_flag[0] != 0 and typo_default[0] == 0
          and plain[0] == 2 and "ModuleNotFoundError" in plain[1] and dash_m[0] == 0 and conf[0] == 0 and ini[0] == 0
          and "2 passed" in pm and "2 skipped" in skips)
    return ok, (f"python_files/classes/functions collected {naming.count('::')} items; strict_markers ini exit {strict_ini[0]}, --strict-markers exit {strict_flag[0]}, "
                f"typo without strict exit {typo_default[0]}; `pytest` exit {plain[0]} vs `python -m pytest` {dash_m[0]}, with conftest.py {conf[0]}, with pythonpath {ini[0]}; "
                f"pytestmark: {pm.strip().splitlines()[-1]}; importorskip/skip: {skips.strip().splitlines()[-1]}")


def class_instance_claim():
    out = scratch_run({"test_i.py": """
        class TestCounter:
            count = 0
            def test_one(self):
                self.count += 1
                assert self.count == 1
            def test_two(self):
                self.count += 1
                assert self.count == 1
    """}, "pytest -q")[1]
    return "2 passed" in out, f"two methods of one class both start from count == 0 (a new object per test): {out.strip().splitlines()[-1]}"


def patch_where_it_is_used():
    files = {"a.py": "def f():\n    return 'real'\n", "b.py": "from a import f\ndef g():\n    return f()\n",
             "test_p.py": """
        from unittest.mock import patch
        import b
        def test_patch_origin_has_no_effect():
            with patch("a.f", return_value="fake"):
                assert b.g() == "real"          # b already holds its own reference to f
        def test_patch_where_it_is_used():
            with patch("b.f", return_value="fake"):
                assert b.g() == "fake"
    """}
    out = scratch_run(files, "pytest -q")[1]
    return "2 passed" in out, f"patching `a.f` does not change `b.g()` (b did `from a import f`), patching `b.f` does: {out.strip().splitlines()[-1]}"


def flask_claims():
    from_import = importlib_check("flask")
    if not from_import:
        SKIPPED.append("the Flask claims (Flask / Flask-SQLAlchemy / beautifulsoup4 are not installed)")
        return None
    files = {}
    for ev in parse_note(note(X)):
        if ev[0] == "file":
            files[ev[2]] = ev[3]
    files["test_claims.py"] = textwrap.dedent("""
        import pytest
        from flask import Flask, url_for
        from flask.testing import FlaskClient
        from app import create_app, db, User
        from config import Config, TestingConfig
        from bs4 import BeautifulSoup

        def test_string_config_name_is_an_import_path():
            with pytest.raises(Exception) as e:
                create_app("testing")
            assert type(e.value).__name__ == "ImportStringError"

        def test_dotted_string_works():
            app = create_app("config.TestingConfig")
            assert app.config["TESTING"] is True

        def test_in_memory_uses_one_shared_connection():
            app = create_app(TestingConfig)
            with app.app_context():
                assert type(db.engine.pool).__name__ == "StaticPool"

        def test_database_needs_an_application_context():
            app = create_app(TestingConfig)
            with pytest.raises(RuntimeError, match="Working outside of application context"):
                User.query.count()

        def test_client_request_needs_no_context_pushed_by_us():
            app = create_app(TestingConfig)
            with app.app_context():
                db.create_all()                      # the tables exist (one shared in-memory connection) ...
            client = app.test_client()               # ... and the client serves a request with no context of ours
            assert client.get("/api/users").status_code == 200

        def test_find_returns_none_and_select_a_list():
            soup = BeautifulSoup("<p>hi</p>", "html.parser")
            assert soup.find("h1") is None
            assert soup.select("li.user") == []
            with pytest.raises(AttributeError):
                soup.find("h1").text

        def test_url_for_needs_server_name_in_app_context():
            app = Flask(__name__)
            @app.route("/hello")
            def hello(): return "hi"
            with app.app_context():
                with pytest.raises(RuntimeError, match="SERVER_NAME"):
                    url_for("hello")
            app.config["SERVER_NAME"] = "localhost"
            with app.app_context():
                assert url_for("hello") == "http://localhost/hello"
    """)
    code, out = scratch_run(files, "pytest -q test_claims.py -p no:warnings")
    return code == 0, f"ImportStringError for 'testing', dotted path works, in-memory SQLite uses StaticPool, DB outside a context raises RuntimeError, find() is None / select() is a list, url_for needs SERVER_NAME: {out.strip().splitlines()[-1]}"


def importlib_check(name):
    import importlib.util
    return importlib.util.find_spec(name) is not None and importlib.util.find_spec("flask_sqlalchemy") is not None and importlib.util.find_spec("bs4") is not None


def coverage_claims():
    code, out = scratch_run({"grade.py": "def grade(m, a):\n    r = 'fail'\n    if m >= 40 and a:\n        r = 'pass'\n    return r\n",
                             "test_g.py": "from grade import grade\ndef test_p(): assert grade(50, True) == 'pass'\ndef test_no_assert(): grade(10, False)\n"},
                            "coverage run --branch -m pytest -q && coverage report -m --include=grade.py")
    stmt100 = re.search(r"grade.py\s+5\s+0\s+2\s+0\s+100%", out) is not None
    return stmt100, f"a test without any assert still gives coverage (grade.py 5 statements, 0 missed, 2 branches, 0 partial): {out.strip().splitlines()[-3]}"


# ---------------------------------------------------------------------------------------------------------------- #
# 2. markdown hygiene (same conventions as the other weeks)
# ---------------------------------------------------------------------------------------------------------------- #
def md_files():
    return sorted(NOTES.glob("*.md"))


def github_slug(heading):
    s = re.sub(r"[`*]", "", heading.strip().lower())
    s = re.sub(r"[^\w\- ]", "", s, flags=re.UNICODE)
    return s.replace(" ", "-")


def no_vitepress_syntax():
    found = []
    for f in md_files():
        in_code = False
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
                if re.match(r"^```\w+ \[", line):
                    found.append(f"{f.name}:{i}")
                continue
            if in_code:
                continue
            if re.match(r"^\s*:::|^== |</?[A-Z]\w+[^>]*/?>", line) or "SessionResources" in line:
                found.append(f"{f.name}:{i}")
    return not found, f"VitePress-only syntax (::: / code-group / <Component/>): {found or 'none'}"


def alerts_and_details():
    bad = []
    for f in md_files():
        t = f.read_text(encoding="utf-8")
        for i, line in enumerate(t.splitlines(), 1):
            m = re.match(r"^> \[!(\w+)\]\s*$", line)
            if m and m.group(1) not in {"NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"}:
                bad.append(f"{f.name}:{i} alert type")
            if re.match(r"^>\s*\[!\w+\]\S", line):
                bad.append(f"{f.name}:{i} text after [!TYPE]")
        if t.count("<details>") != t.count("</details>"):
            bad.append(f"{f.name}: unbalanced <details>")
        for m in re.finditer(r"<summary>(.*?)</summary>", t, re.S):
            if "`" in m.group(1):
                bad.append(f"{f.name}: backticks inside <summary> ({m.group(1)[:30]!r})")
    return not bad, f"alerts written correctly, <details> balanced, no backticks in <summary>: {bad or 'ok'}"


def fences_closed():
    bad = []
    for f in md_files():
        open_ = False
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"^(\s*)```(.*)$", line)
            if not m:
                continue
            if not open_:
                open_ = True
                if "[" in m.group(2):
                    bad.append(f"{f.name}:{i} labelled fence {line!r}")
            else:
                open_ = False
                if m.group(2).strip():
                    bad.append(f"{f.name}:{i} closing fence {line!r}")
        if open_:
            bad.append(f"{f.name}: unclosed fence")
    return not bad, f"fences closed cleanly: {bad or 'ok'}"


def tables_consistent():
    bad = []
    for f in md_files():
        in_code, width = False, None
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
            if in_code:
                continue
            if line.startswith("|"):
                cells = len(re.split(r"(?<!\\)\|", re.sub(r"`[^`]*`", lambda m: m.group(0).replace("|", "\\|"), line).rstrip().rstrip("|")[1:]))
                if width is None:
                    width = cells
                elif cells != width:
                    bad.append(f"{f.name}:{i} {cells} cells, header has {width}")
            else:
                width = None
    return not bad, f"every table row has as many cells as its header: {bad or 'ok'}"


def links_resolve():
    bad, n = [], 0
    for f in md_files():
        raw = f.read_text(encoding="utf-8")
        text_ = re.sub(r"```.*?```", "", raw, flags=re.S)
        for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)\)", text_):
            url = m.group(1)
            if re.match(r"(https?:|mailto:)", url):
                continue
            n += 1
            path, _, anchor = url.partition("#")
            target = (f.parent / path).resolve() if path else f
            if not target.exists():
                bad.append(f"{f.name}: {url} (not found)")
            elif anchor and target.suffix == ".md":
                tt = re.sub(r"```.*?```", "", target.read_text(encoding="utf-8"), flags=re.S)
                slugs = {github_slug(h) for h in re.findall(r"^#{1,6}\s+(.*)$", tt, re.M)}
                if anchor not in slugs:
                    bad.append(f"{f.name}: {url} (no such heading)")
    return not bad, f"{n} local links and anchors checked: {bad or 'all resolve'}"


def no_personal_data():
    bad = []
    for f in md_files():
        t = f.read_text(encoding="utf-8")
        bad += [f"{f.name}: {m}" for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+|/home/\w+|Downloaded by|quizpractice", t)
                if not m.endswith(("example.com", "example.org"))]
        bad += [f"{f.name}: user@host prompt" for _ in re.findall(r"^\S+@\S+ .*\$ ", t, re.M)]
    return not bad, f"no person's name, e-mail, home path or shell prompt in the notes: {bad or 'none'}"


# ---------------------------------------------------------------------------------------------------------------- #
if __name__ == "__main__":
    print("=" * 78 + "\nWeek 10 claim checker\n" + "=" * 78 + "\n")
    for f in NOTE_FILES:
        check(f, "every file / command / output of the note, replayed", lambda f=f: replay_check(f))
    check(B, "exit codes 0 / 1 / 2 / 4 / 5, the progress marks . F E s x X, xfail / xpass / strict xpass", exit_codes_and_marks)
    check(B, "a class gets a new object for every test method", class_instance_claim)
    check(B, "naming options, `strict_markers`, `pytest` vs `python -m pytest` (conftest.py / pythonpath fixes), pytestmark, skip / importorskip", configuration_claims)
    check(F, "-k is a case-insensitive substring of test / class / marker names, -m with and / or / not", selection_claims)
    check(T, "unittest.mock.patch must replace the name where it is used", patch_where_it_is_used)
    check(T, "100% coverage does not need an assert", coverage_claims)
    check(X, "Flask claims: import path of the config, StaticPool, contexts, url_for, BeautifulSoup find / select", flask_claims)
    check("week10/*.md", "no VitePress-only syntax (::: / code-group)", no_vitepress_syntax)
    check("week10/*.md", "alerts, <details> and <summary> written correctly", alerts_and_details)
    check("week10/*.md", "fences are closed cleanly", fences_closed)
    check("week10/*.md", "every table row has the same number of cells as its header", tables_consistent)
    check("week10/*.md", "every local link and #anchor resolves", links_resolve)
    check("week10/*.md", "no personal data in the notes", no_personal_data)

    wrong = [f for ok, f in RESULTS if not ok]
    print("=" * 78)
    print(f"{len(RESULTS)} checks, {len(RESULTS) - len(wrong)} OK, {len(wrong)} WRONG")
    if wrong:
        print("files with WRONG statements:", ", ".join(sorted(set(wrong))))
    print("\nNOT VERIFIABLE HERE (kept because they are standard, but not executed):")
    for s in SKIPPED + [
        "pytest exit code 3 (an internal error of pytest) and the exact wording of the `-h` help",
        "the plugins named in passing (pytest-cov, pytest-mock, pytest-xdist, pytest-flask); only coverage.py itself and unittest.mock were run",
        "Jest / JUnit / Selenium / Cypress / Playwright / JMeter / CI services: the tool list is descriptive and was not run",
        "external links (pytest, Flask, BeautifulSoup and coverage.py documentation)",
    ]:
        print("  -", s)
    sys.exit(1 if wrong else 0)
