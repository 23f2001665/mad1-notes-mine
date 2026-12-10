# Pytest Features

In the previous section, we discussed the basics of writing tests in pytest. Now let's explore some of the key features of pytest that make it a powerful and flexible testing framework for Python.

> [!NOTE]
> As in the previous note, every example was run with pytest 9 and the `Output` blocks are real (the platform / folder / plugin lines and the timings are left out). A block whose first line is a comment such as `# test_example.py` is a file; `# conftest.py` and `# pytest.ini` are files too. [`verify_week10_claims.py`](verify_week10_claims.py) replays them all.

## Fixtures

Fixtures are a powerful feature in pytest that allow us to set up an environment for our tests. They can be used to create test data, set up database connections, or perform any necessary setup before running the tests. Fixtures are defined using the `@pytest.fixture` decorator and can be used in test functions by including them as parameters. Fixtures act like dependency injection—pytest automatically provides required resources based on function parameters. Here's an example of how to use fixtures in pytest:

<!-- fresh -->

```python
# test_example.py
import pytest

@pytest.fixture
def sample_data():
    return {"name": "Alice", "age": 30}

# now we can use the sample_data fixture in our test function
def test_sample_data(sample_data): # we don't need to call the function
    assert sample_data["name"] == "Alice"
    assert sample_data["age"] == 30
```

In this example, the `sample_data` fixture returns a dictionary with some sample data. The `test_sample_data` function uses the fixture by including it as a parameter, and pytest will automatically call the fixture function and pass its return value to the test function.

```bash
pytest test_example.py -v
```

Output:

```text
test_example.py::test_sample_data PASSED                                 [100%]
```

By default a fixture is created **again for every test** that asks for it, so one test cannot spoil the data of another. Two more things fixtures can do:

- **Use other fixtures**: a fixture can list another fixture as a parameter, and pytest builds them in the right order.
- **Clean up after the test**: a fixture that uses `yield` instead of `return` runs the code after the `yield` once the test is over, even if the test failed. This is explained with generators in the [Flask testing note](10-pytest-flask-integration.md#intro-to-generators-and-yield).

<!-- fresh -->

```python
# test_chain.py
import pytest

@pytest.fixture
def user():
    return {"name": "Alice"}

@pytest.fixture
def greeting(user):                  # a fixture that needs another fixture
    return "Hello, " + user["name"]

@pytest.fixture
def resource():
    print("open")                    # setup
    yield "the resource"
    print("close")                   # teardown: runs even when the test fails

def test_greeting(greeting):
    assert greeting == "Hello, Alice"

def test_resource(resource):
    assert resource == "the resource"
    assert False                     # the teardown still runs
```

```bash
pytest test_chain.py
```

Output:

```text
test_chain.py .F                                                         [100%]
...
----------------------------- Captured stdout setup ------------------------------
open
----------------------------- Captured stdout teardown -----------------------------
close
...
========================= 1 failed, 1 passed in 0.00s ==========================
```

### Fixture Scope

Fixtures can have different scopes, which determine how often the fixture is set up and torn down. The available scopes, from the narrowest to the widest, are:

| Scope | The fixture is set up and torn down |
| --- | --- |
| `function` | for each test function (**default**) |
| `class` | once per test class |
| `module` | once per test module (file) |
| `package` | once per test package (a folder of tests). This is useful for larger projects with multiple modules and subpackages. |
| `session` | once for the whole test run |

To see how often each scope builds its fixture, count the calls (`-s` shows the `print`):

<!-- fresh -->

```python
# test_scope_counts.py
from collections import Counter

import pytest

calls = []

@pytest.fixture(scope="function")
def f():
    calls.append("function")

@pytest.fixture(scope="class")
def c():
    calls.append("class")

@pytest.fixture(scope="module")
def m():
    calls.append("module")

class TestA:
    def test_1(self, f, c, m): pass
    def test_2(self, f, c, m): pass

class TestB:
    def test_3(self, f, c, m): pass

def test_report():
    print(dict(Counter(calls)))
```

```bash
pytest test_scope_counts.py -s -q
```

Output:

```text
...{'module': 1, 'class': 2, 'function': 3}
.
4 passed in 0.00s
```

(The three dots are the first three tests; the dictionary is printed while the fourth test runs.) Three tests used the fixtures: the `function` fixture was built 3 times, the `class` fixture twice (once for `TestA`, once for `TestB`) and the `module` fixture once. Fixtures of a wider scope are built **first** (`module` appears before `class` before `function` in the dictionary).

A wider scope is faster (an expensive setup is done once), but then **the tests share one object**:

<!-- fresh -->

```python
# test_example.py
import pytest

@pytest.fixture(scope="module") # this fixture will be set up once for the entire module and shared among all tests in the module
def sample_data():
    return {"name": "Alice", "age": 30}

def test_sample_data1(sample_data):
    assert sample_data["age"] == 30
    sample_data["name"] = "Bob" # this will affect all tests that use the sample_data fixture

def test_sample_data2(sample_data):
    assert sample_data["name"] == "Bob"
```

```bash
pytest test_example.py
```

Output:

```text
test_example.py ..                                                       [100%]

============================== 2 passed in 0.00s ===============================
```

Both tests pass, **but only because they ran in this order**. Run the second one alone and it fails, because `Bob` was set by the first test:

```bash
pytest test_example.py::test_sample_data2
```

Output:

```text
E       AssertionError: assert 'Alice' == 'Bob'
...
============================== 1 failed in 0.00s ===============================
```

> [!WARNING]
> A test that works only after another test is a bug waiting to happen (running one test alone, running in a different order, or in parallel with `pytest-xdist` breaks it). Use a wide scope only for data that the tests **do not modify** (a database connection, a read-only configuration), and give each test its own copy of anything it changes.

### conftest.py

The `conftest.py` file is a special configuration file in pytest that allows us to define fixtures and hooks that can be shared across multiple test modules. It is typically placed in the root directory of the test suite or in a subdirectory, and pytest will automatically discover and use the fixtures defined in it. This is useful for organizing and reusing fixtures across different test modules without having to import them explicitly. For example, if we have a `conftest.py` file with the following content:

<!-- fresh -->

```python
# conftest.py
import pytest

@pytest.fixture
def sample_data():
    return {"name": "Alice", "age": 30}
```

We can then use the `sample_data` fixture in any test module within the same directory or subdirectories without having to import it:

```python
# test_one.py
def test_sample_data(sample_data):
    assert sample_data["name"] == "Alice"
    assert sample_data["age"] == 30
```

When we run the tests, pytest will automatically discover the `sample_data` fixture from the `conftest.py` file and use it in the test function. A fixture is looked up from the **closest** place outwards: the test module itself, then the `conftest.py` of its folder, then the `conftest.py` of the parent folders. So a local fixture takes precedence over the one in `conftest.py` if there is a name conflict:

```python
# test_two.py
import pytest

@pytest.fixture
def sample_data():                      # hides the fixture of conftest.py, only in this file
    return {"name": "Local", "age": 1}

def test_local_wins(sample_data):
    assert sample_data["name"] == "Local"
```

```bash
pytest test_one.py test_two.py -v
```

Output:

```text
test_one.py::test_sample_data PASSED                                     [ 50%]
test_two.py::test_local_wins PASSED                                      [100%]
```

> [!NOTE]
> The name `conftest.py` is a convention in pytest. It must be named exactly `conftest.py` for pytest to recognize it as a configuration file. If we name it differently, pytest will not discover the fixtures defined in it unless imported or configured explicitly.

### Built-in fixtures

pytest ships fixtures that we only have to ask for by name:

| Fixture | What it gives us |
| --- | --- |
| `tmp_path` | a **new empty temporary folder** for the test, as a `pathlib.Path` (the older `tmpdir` returns a `py.path.local` object and is legacy) |
| `capsys` | what the code printed (`capsys.readouterr().out`) |
| `monkeypatch` | temporarily change an attribute, a dictionary item or an environment variable; the change is **undone after the test** |

<!-- fresh -->

```python
# test_builtin.py
import os

def test_tmp_path(tmp_path):
    file = tmp_path / "example.txt"
    file.write_text("Hello tmp_path")
    assert file.read_text() == "Hello tmp_path"

def test_capsys(capsys):
    print("hello")
    captured = capsys.readouterr()
    assert captured.out == "hello\n"

def test_monkeypatch(monkeypatch):
    monkeypatch.setenv("APP_MODE", "testing")
    assert os.environ["APP_MODE"] == "testing"

def test_the_change_was_undone():
    assert "APP_MODE" not in os.environ
```

```bash
pytest test_builtin.py -v
```

Output:

```text
test_builtin.py::test_tmp_path PASSED                                    [ 25%]
test_builtin.py::test_capsys PASSED                                      [ 50%]
test_builtin.py::test_monkeypatch PASSED                                 [ 75%]
test_builtin.py::test_the_change_was_undone PASSED                       [100%]
```

## Markers

Markers are a way to categorize and organize tests in pytest. They allow us to label tests with specific tags, which can be used to selectively run or skip tests based on certain criteria. We can define custom markers using the `@pytest.mark` decorator.

<!-- fresh -->

```python
# test_example.py
import pytest

@pytest.mark.slow
def test_slow_function():
    pass

@pytest.mark.fast
def test_fast_function():
    raise Exception("This test is broken!")
```

To run only the tests marked as `slow`, we can use the following command:

```bash
pytest -m slow
```

Output:

```text
collected 2 items / 1 deselected / 1 selected
...
================= 1 passed, 1 deselected, 2 warnings in 0.00s ==================
```

In this example, we have two test functions, one marked as `slow` and the other marked as `fast`. When we run the tests with the `-m slow` option, only the test marked as `slow` will be executed, while the test marked as `fast` will be deselected (so it never fails). By default, user-defined markers will throw a warning when used. That's why we have `2 warnings`, `1 passed`, and `1 deselected` in the output. The warning is `PytestUnknownMarkWarning: Unknown pytest.mark.slow - is this a typo?`.

> [!NOTE]
> - If we don't select which markers to run, all the tests will be executed.
> - By default, user-defined markers don't have any special meaning and throw a warning when used. To avoid this warning we **register** the marker in the `pytest.ini` configuration file:

```ini
# pytest.ini
[pytest]
markers =
    slow: tests that take a long time
    fast: quick tests
```

```bash
pytest -m slow
```

Output:

```text
================== 1 passed, 1 deselected in 0.00s ==================
```

The warnings are gone, and `pytest --markers` now lists our markers with their descriptions. Registering has one more benefit: with `--strict-markers` (or `strict_markers = true` in `pytest.ini`) a misspelled marker such as `@pytest.mark.slwo` becomes an **error** instead of a test that silently is never selected.

### Marker Types

Markers can be categorized into different types based on their purpose and usage. Here are some common types of markers in pytest:

- **Custom Markers**: These are user-defined markers that can be created to categorize tests based on specific criteria. For example, we can create markers like `slow`, `fast`, `database`, etc., to label tests based on their characteristics or requirements.
- **Built-in Markers**: Pytest provides several built-in markers that have specific meanings and behaviors. Some common built-in markers include:
  - `skip`: Used to skip a test unconditionally.
  - `skipif`: Used to skip a test conditionally based on a specified condition.
  - `xfail`: Used to mark a test as expected to fail due to known issues or bugs.
  - `parametrize`: Used to run a test function with different sets of input data.
  - `usefixtures`: Used to specify that a test function should use a particular fixture.

### Marker Algebra

Pytest markers follow the rules of boolean algebra, which means we can combine markers using logical operators like `and`, `or`, and `not`. This allows us to create complex test selection criteria based on multiple markers. For example, if we want to run tests that are marked as `slow` and not marked as `fast`, we can use the following command:

```bash
pytest -m "slow and not fast"
```

Output:

```text
collected 2 items / 1 deselected / 1 selected
...
================== 1 passed, 1 deselected in 0.00s ==================
```

This is equivalent of `{slow} ∩ {not fast}` in set theory, which means we want to run tests that are in the `slow` set and not in the `fast` set. With `or` we get the union: `pytest -m "slow or fast"` selects both tests.

### Marker Inheritance

Markers can also be inherited by test classes and modules. If we mark a test class with a specific marker, all the test functions within that class will inherit that marker. Similarly, if we mark a test module with a specific marker, all the test functions within that module will inherit that marker. This allows us to organize our tests and apply markers at different levels of our test suite.

<!-- fresh -->

```python
# test_inherit.py
import pytest

@pytest.mark.slow
class TestSlowFunctions:
    def test_slow_function1(self):
        pass
    def test_slow_function2(self):
        pass

def test_not_marked():
    pass
```

```ini
# pytest.ini
[pytest]
markers =
    slow: tests that take a long time
```

In this example, the `TestSlowFunctions` class is marked as `slow`, which means that both `test_slow_function1` and `test_slow_function2` will inherit the `slow` marker. When we run the tests with the `-m slow` option, both of these test functions will be executed and `test_not_marked` is deselected:

```bash
pytest -m slow -v
```

Output:

```text
test_inherit.py::TestSlowFunctions::test_slow_function1 PASSED           [ 50%]
test_inherit.py::TestSlowFunctions::test_slow_function2 PASSED           [100%]
...
======================= 2 passed, 1 deselected in 0.00s ========================
```

To mark **every test of a file**, write `pytestmark = pytest.mark.slow` once at the top level of the module.

## Parametrization

Parametrization is a built-in-marker in pytest that allows us to run a test function with different sets of input data. This is useful for testing the same functionality with multiple inputs without having to write separate test functions for each case. We can use the `@pytest.mark.parametrize` decorator to achieve this.

<!-- fresh -->

```python
# test_example.py
import pytest

@pytest.mark.parametrize("x,y, expected", [
    (1, 2, 3),
    (2, 3, 5),
    (3, 3, 7)
])
def test_addition(x, y, expected):
    assert x + y == expected

def test_subtraction():
    assert 5 - 2 == 3
```

In this example, the `test_addition` function will be run three times with different values of `x`, `y`, and `expected`. Each run is a separate test with its own id (`test_addition[1-2-3]`).

Running the tests will give us the following output:

```bash
pytest test_example.py
```

Output:

```text
FAILED test_example.py::test_addition[3-3-7] - assert (3 + 3) == 7
========================= 1 failed, 3 passed in 0.00s ==========================
```

In this output, we can see that the first two test cases for addition passed, while the third test case failed because `3 + 3` does not equal `7`. The failure is reported **for that parameter set only**, so the other cases still run. The `test_subtraction` function is not parametrized and will be executed as a regular test. Because `parametrize` is itself a marker, `-m parametrize` selects only the parametrized tests:

```bash
pytest -m parametrize test_example.py
```

Output:

```text
================== 1 failed, 2 passed, 1 deselected in 0.00s ===================
```

Stacking two `parametrize` decorators runs **every combination**, and `pytest.param` lets one case carry its own id or marker:

<!-- fresh -->

```python
# test_stack.py
import pytest

@pytest.mark.parametrize("x", [1, 2])
@pytest.mark.parametrize("y", [10, 20, 30])
def test_product(x, y):
    assert x * y > 0

@pytest.mark.parametrize("n, is_even", [
    (2, True),
    (3, False),
    pytest.param(4, False, id="bug-in-the-data", marks=pytest.mark.xfail),
])
def test_even(n, is_even):
    assert (n % 2 == 0) == is_even
```

```bash
pytest test_stack.py -v
```

Output:

```text
collecting ... collected 9 items

test_stack.py::test_product[10-1] PASSED                                 [ 11%]
test_stack.py::test_product[10-2] PASSED                                 [ 22%]
test_stack.py::test_product[20-1] PASSED                                 [ 33%]
test_stack.py::test_product[20-2] PASSED                                 [ 44%]
test_stack.py::test_product[30-1] PASSED                                 [ 55%]
test_stack.py::test_product[30-2] PASSED                                 [ 66%]
test_stack.py::test_even[2-True] PASSED                                  [ 77%]
test_stack.py::test_even[3-False] PASSED                                 [ 88%]
test_stack.py::test_even[bug-in-the-data] XFAIL                          [100%]
```

2 × 3 = 6 combinations (the decorator nearest to the function, `y`, comes first in the id).

## Skipping Tests

Sometimes, we may want to skip certain tests based on specific conditions. Pytest provides the `@pytest.mark.skip` and `@pytest.mark.skipif` decorators to skip tests unconditionally or conditionally, respectively.

<!-- fresh -->

```python
# test_example.py
import pytest

@pytest.mark.skip(reason="This test is not relevant for the current environment.")
def test_irrelevant():
    pass
@pytest.mark.skipif(condition=True, reason="This test is skipped because the condition is true.")
def test_conditional_skip():
    pass

def test_normal():
    assert 1 + 1 == 2
```

run the tests:

```bash
pytest test_example.py
```

Output:

```text
test_example.py ss.                                                      [100%]

========================= 1 passed, 2 skipped in 0.00s =========================
```

In this example, the `test_irrelevant` function is skipped unconditionally with a reason provided, while the `test_conditional_skip` function is skipped conditionally based on the value of `condition`. The `test_normal` function will be executed as a regular test. The reasons are hidden unless we ask for them with `-rs`:

```bash
pytest test_example.py -rs
```

Output:

```text
SKIPPED [1] test_example.py:4: This test is not relevant for the current environment.
SKIPPED [1] test_example.py:7: This test is skipped because the condition is true.
```

In real projects the condition is a real check, for example `@pytest.mark.skipif(sys.platform == "win32", reason="needs a POSIX shell")`. A skip can also be decided **inside** a test with `pytest.skip("reason")`, and `pytest.importorskip("module")` skips the test when an optional library is not installed.

## Expected Failures

Pytest also provides a way to mark tests that are expected to fail using the `@pytest.mark.xfail` decorator. This is useful for tests that are known to fail due to bugs or unimplemented features, but we still want to include them in our test suite.

<!-- fresh -->

```python
# test_example.py
import pytest

@pytest.mark.xfail(reason="This test is expected to fail due to a known bug.")
def test_known_issue():
    assert 1 + 1 == 3
def test_normal():
    assert 1 + 1 == 2
```

run the tests:

```bash
pytest test_example.py
```

Output:

```text
test_example.py x.                                                       [100%]

======================== 1 passed, 1 xfailed in 0.00s ==========================
```

In this example, the `test_known_issue` function is marked as expected to fail with a reason provided. When we run the tests, we see that it is reported as `xfailed`, indicating that it failed as expected, while the `test_normal` function passed successfully. The run is **green** (exit code 0): an expected failure does not break the build.

> [!NOTE]
> **pass in xfail.** If a test marked with `@pytest.mark.xfail` unexpectedly passes, it will be reported as `xpassed`, indicating that it passed when it was expected to fail. By default an `xpassed` test does **not** fail the run, so nobody notices that the bug was fixed. With `@pytest.mark.xfail(strict=True)` an unexpected pass **is reported as a failure** and the run turns red, which reminds us to remove the marker.

<!-- fresh -->

```python
# test_xpass.py
import pytest

@pytest.mark.xfail(reason="fixed already")
def test_fixed():
    assert 1 + 1 == 2

@pytest.mark.xfail(strict=True, reason="strict")
def test_fixed_strict():
    assert 1 + 1 == 2
```

```bash
pytest test_xpass.py
```

Output:

```text
test_xpass.py XF                                                         [100%]
...
[XPASS(strict)] strict
...
=================== 1 failed, 1 xpassed in 0.00s ====================
```

## Flags in pytest

Pytest provides several command-line flags that can be used to control the behavior of the test runner. Some common flags include:

- `-v` or `--verbose`: Increases the verbosity of the test output, showing more details about each test case.
- `-q` or `--quiet`: Decreases the verbosity of the test output, showing only the summary of test results.
- `-s`: Disables output capturing, allowing you to see print statements and other output from the tests in real-time.
- `-k`: Allows you to specify an expression to select tests based on their names or markers. For example, `pytest -k "addition"` will run all tests that have "addition" in their name. It matches substrings (not case sensitive) in test names, class names, and other identifiers (like markers). So `pytest -k "add"` will also run tests with "addition" in their name. Expressions use `and`, `or`, `not` like markers do.
- `-m`: Allows you to specify a marker expression to select tests based on their markers. For example, `pytest -m "slow"` will run all tests marked with `slow`.
- `-x` or `--exitfirst`: Stops the test run after the first failure is encountered.
- `--maxfail`: Specifies the maximum number of test failures before pytest stops running the tests. For example, `pytest --maxfail=2` will stop the test run after 2 failures.
- `--tb`: Controls the traceback style for failed tests. For example, `pytest --tb=short` will show a shorter traceback for failed tests (`--tb=no` shows none).
- `--disable-warnings`: Suppresses warning messages during the test run.
- `--collect-only` (`--co`): lists the tests that would run, without running them.
- `-rA`: adds a short summary line for **every** test (`-rs` skipped, `-rx` xfailed, `-rf` failed, `-ra` all except passed).

These flags can be combined to customize the test run according to your needs. For example, you can run tests with increased verbosity and select specific tests based on their names or markers using a combination of `-v`, `-k`, and `-m` flags. Let us try the selection and stopping flags on one file:

<!-- fresh -->

```python
# test_flags.py
def test_addition_ok():
    assert 1 + 1 == 2

def test_addition_bad():
    assert 1 + 1 == 3

def test_subtraction_bad():
    assert 1 - 1 == 1

def test_slow_one():
    pass

def test_hello():
    print("hello from the test")
```

```bash
pytest test_flags.py -k addition -q
```

Output:

```text
FAILED test_flags.py::test_addition_bad - assert (1 + 1) == 3
1 failed, 1 passed, 3 deselected in 0.00s
```

(`-k addition` selected the two tests with `addition` in the name and deselected the other three.)

```bash
pytest test_flags.py -x -q --disable-warnings
```

Output:

```text
FAILED test_flags.py::test_addition_bad - assert (1 + 1) == 3
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 1 passed in 0.00s
```

```bash
pytest test_flags.py -k "hello" -s -q
```

Output:

```text
hello from the test
.
1 passed, 4 deselected in 0.00s
```

Without `-s` the `print` of a **passing** test is captured and thrown away (pytest shows it only for failed tests).

## Summary

In this section, we explored some of the key features of pytest, including fixtures, markers, parametrization, skipping tests, expected failures, and command-line flags. These features make pytest a powerful and flexible testing framework for Python, allowing us to write efficient and organized tests for our code. In the next section, we will focus on testing Flask applications with pytest.

Pytest also supports various plugins that can extend its functionality, such as `pytest-cov` for measuring test coverage, `pytest-mock` for mocking objects in tests, and `pytest-xdist` for running tests in parallel. These plugins can be easily installed and integrated into your pytest workflow to enhance your testing capabilities.

In the next section, we will focus on writing unit tests using pytest for flask applications. Till then you can explore the pytest documentation and try out the features we discussed in this section to get a better understanding of how pytest works and how it can be used to write effective tests for your Python code.

### Complete Code Example

Three files in one folder: the tests, a module that holds a fixture (`file2.py`), a `conftest.py` that holds another one, and a `pytest.ini` that registers the two custom markers.

<!-- fresh -->

```python
# test_xfails.py
import pytest

#skip
@pytest.mark.skip(reason="Work in progress")
def test_feature0():
    assert False   # <-- This will be *skipped*, not executed

#xfail
@pytest.mark.xfail(reason="Bug #101")
def test_feature1():
    assert 1 == 2  # <-- Expected to fail

#xpass
@pytest.mark.xfail(reason="Bug #101")
def test_feature2():
    assert 1 == 1  # <-- Expected to fail, but will return XPASS, This demonstrates XPASS (unexpected pass)

#parameterize
@pytest.mark.parametrize("a, b, result", [(1, 2, 3), (4, 5, 9), (1, 5, 8)])
def test_feature3(a, b, result):
    assert a + b == result


#custom markers
@pytest.mark.my_marker_1
def test_feature4():
    assert  1 == 1

@pytest.mark.my_marker_1
def test_feature5():
    assert 1 == 2

@pytest.mark.my_marker_2
def test_feature6():
    assert 1 == 1

@pytest.mark.my_marker_2
def test_feature7():
    assert 1 == 2


#fixture and conftest.py
# scope defines how often the fixture be running. For every function or class or module or session or package.
@pytest.fixture(scope='function')  # or it can be class, module or session or package
def data_list():
    return [1, 2, 3]

def test_feature8(data_list):
    assert sum(data_list) == 6

def test_feature9(data_list):
    assert sum(data_list) == 5

# While fixtures can be imported, the preferred way to share them is via conftest.py
from file2 import data_list2        # [2, 4, 6]

def test_feature10(data_list2):
    assert sum(data_list2) == 12

def test_feature11(data_list2):
    assert sum(data_list2) == 11

# we can also use conftest.py to import fixture in all files in the current directory and subdirectories.
# import not needed it is present in downward hierarchy scope.

def test_feature12(data_list3):     # [4, 5, 9]
    print("hello")                  # use -s flag `pytest -s` to see the output from print()
    assert sum(data_list3) == 18

def test_feature13(data_list3):
    assert sum(data_list3) == 20

#tmpdir (legacy)
def test_tmpdir(tmpdir):
    file = tmpdir.join("example.txt")
    file.write("Hello pytest")
    assert file.read() == "Hello pytest"

#tmp_path (modern, pathlib)
def test_tmp_path(tmp_path):
    file = tmp_path / "example.txt"
    file.write_text("Hello tmp_path")
    assert file.read_text() == "Hello tmp_path"

class TestMath:
    def test_addition(self):
        assert 1 + 1 == 2

    def test_subtraction(self):
        assert 2 - 1 == 1

    def test_multiplication(self):
        assert 2 * 3 == 6
```

```python
# file2.py
import pytest

@pytest.fixture
def data_list2():
    return [2, 4, 6]
```

```python
# conftest.py
import pytest

@pytest.fixture
def data_list3():
    return [4, 5, 9]
```

```ini
# pytest.ini
[pytest]
markers =
    my_marker_1: first group of demo tests
    my_marker_2: second group of demo tests
```

```bash
pytest -s -v
```

Output:

```text
collecting ... collected 21 items

test_xfails.py::test_feature0 SKIPPED (Work in progress)
test_xfails.py::test_feature1 XFAIL (Bug #101)
test_xfails.py::test_feature2 XPASS (Bug #101)
test_xfails.py::test_feature3[1-2-3] PASSED
test_xfails.py::test_feature3[4-5-9] PASSED
test_xfails.py::test_feature3[1-5-8] FAILED
test_xfails.py::test_feature4 PASSED
test_xfails.py::test_feature5 FAILED
test_xfails.py::test_feature6 PASSED
test_xfails.py::test_feature7 FAILED
test_xfails.py::test_feature8 PASSED
test_xfails.py::test_feature9 FAILED
test_xfails.py::test_feature10 PASSED
test_xfails.py::test_feature11 FAILED
test_xfails.py::test_feature12 hello
PASSED
test_xfails.py::test_feature13 FAILED
test_xfails.py::test_tmpdir PASSED
test_xfails.py::test_tmp_path PASSED
test_xfails.py::TestMath::test_addition PASSED
test_xfails.py::TestMath::test_subtraction PASSED
test_xfails.py::TestMath::test_multiplication PASSED
...
FAILED test_xfails.py::test_feature3[1-5-8] - assert (1 + 5) == 8
FAILED test_xfails.py::test_feature5 - assert 1 == 2
FAILED test_xfails.py::test_feature7 - assert 1 == 2
FAILED test_xfails.py::test_feature9 - assert 6 == 5
FAILED test_xfails.py::test_feature11 - assert 12 == 11
FAILED test_xfails.py::test_feature13 - assert 18 == 20
==== 6 failed, 12 passed, 1 skipped, 1 xfailed, 1 xpassed in 0.00s =====
```

The count: 21 tests were collected (`test_feature3` counts three times), 6 failed, 12 passed, 1 skipped, 1 expected failure (`x`), and 1 unexpected pass (`X`). The `-s` flag lets `hello` appear on the line of `test_feature12`.

### References

- [pytest documentation](https://docs.pytest.org/en/stable/)
- [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- [pytest command-line options](https://docs.pytest.org/en/stable/reference/reference.html#command-line-flags)
- [pytest markers](https://docs.pytest.org/en/stable/how-to/mark.html)

## Practice questions

<details>
<summary>1. Two tests share a module-scoped fixture that returns a list. Test 1 appends 1 to it. What does test 2 see?</summary>

The list **with** the 1: a module-scoped fixture is created once and the same object is handed to every test of the module.

</details>

<details>
<summary>2. <code>pytest -m "slow and not fast"</code> vs <code>pytest -k slow</code>?</summary>

`-m` selects by **markers** with boolean algebra; `-k` selects by a case-insensitive **substring** of the names (test, class, module, and also marker names).

</details>

<details>
<summary>3. A test is marked <code>xfail</code> and passes. Is the run red or green?</summary>

Green, and the test is reported as `xpassed`, unless the marker is `xfail(strict=True)`, in which case the run fails.

</details>

<details>
<summary>4. How many tests run for <code>@parametrize("a", [1,2,3])</code> stacked on <code>@parametrize("b", [4,5])</code>?</summary>

6: every combination (3 × 2).

</details>
