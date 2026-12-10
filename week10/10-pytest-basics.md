# PyTest

In the previous section, we discussed various types of testing and tools for testing. Now, let's focus on unit testing in Python using PyTest.

PyTest is a popular testing framework for Python that allows us to write simple and scalable test cases. It provides a rich set of features for writing and running tests, including fixtures, parameterization, and powerful assertions. PyTest is an independent testing framework, but it is compatible with Python’s built-in unittest framework and provides a more user-friendly and flexible interface for writing tests.

To get started with PyTest, we can install it using pip:

```bash
pip install pytest
```

or, in a project managed with `uv`:

```bash
uv add pytest
```

Once we have PyTest installed, we can create a test file (e.g., `test_example.py`) and write our test cases.

> [!NOTE]
> Every example of this week was run for real; the `Output` blocks are what pytest 9 printed (the lines about the platform, the folder and the plugins, and the exact timings, are left out because they are different on every machine). A block whose first line is a comment such as `# test_example.py` is a file you can save under that name. [`verify_week10_claims.py`](verify_week10_claims.py) replays all of them.

## Naming Conventions

PyTest uses specific naming conventions by default to discover test files, classes, and functions. Here are the default conventions:

- Test files should be named starting with `test_` or ending with `_test.py` (e.g., `test_example.py` or `example_test.py`).
- Test classes should be named starting with `Test` (e.g., `TestExample`) and must **not** have an `__init__` method.
- Test functions (and methods inside a `Test` class) should be named starting with `test_` (e.g., `test_addition`).

PyTest will automatically discover and run any test files, classes, and functions that follow these naming conventions. We can also customize the naming conventions if needed by using command-line options or configuration files (`python_files`, `python_classes` and `python_functions` in `pytest.ini`).

Anything that does not follow the convention is **silently ignored**, which is a classic reason for "my test never ran":

<!-- fresh -->

```python
# check_me.py
def test_x():
    assert True
```

```python
# me_test.py
def test_y():
    assert True

class Check:                      # does not start with Test
    def test_z(self):
        assert True

class TestOk:
    def test_a(self):
        assert True
    def check_b(self):            # does not start with test_
        assert True
```

```bash
pytest --collect-only -q
```

Output:

```text
me_test.py::test_y
me_test.py::TestOk::test_a

2 tests collected in 0.00s
```

`check_me.py` (file name), `Check` (class name) and `check_b` (method name) were not collected. A class **with an `__init__`** is also skipped, but pytest at least warns us:

<!-- fresh -->

```python
# test_init.py
class TestWithInit:
    def __init__(self):
        self.x = 1

    def test_x(self):
        assert self.x == 1
```

```bash
pytest test_init.py
```

Output:

```text
collected 0 items

=============================== warnings summary ===============================
test_init.py:2
  test_init.py:2: PytestCollectionWarning: cannot collect test class 'TestWithInit' because it has a __init__ constructor (from: test_init.py)
    class TestWithInit:

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
============================== 1 warning in 0.00s ==============================
```

## Writing and Running Test Cases

Here is an example of a simple test case using PyTest:

<!-- fresh -->

```python
# test_example.py
def add(a, b):
    return a + b

def test_addition():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0
    assert add(0, 0) == 0
```

To run the tests, we have to execute the `pytest` command in the terminal:

```bash
pytest test_example.py
```

Output:

```text
collected 1 item

test_example.py .                                                        [100%]

============================== 1 passed in 0.00s ===============================
```

PyTest will automatically discover the test file `test_example.py` and run the `test_addition` function. Every `.` is one passed test. If all assertions pass, we will see a success message. If any assertion fails, we will get a detailed error message indicating which assertion failed and what the expected and actual values were.

We can also run specific test files, classes, or functions by providing their names as arguments to the `pytest` command. The name of a test written as `file::class::function` is called its **node id**:

```sh
pytest test_example.py
pytest test_example.py::TestExample
pytest test_example.py::TestExample::test_addition
```

This allows us to run specific tests without having to run the entire test suite, which can be useful for debugging and development purposes. (The last two lines assume that `test_example.py` has a class called `TestExample`; the next sections have one.) With `-v` pytest prints one line per test, using exactly these node ids:

```bash
pytest test_example.py -v
```

Output:

```text
collecting ... collected 1 item

test_example.py::test_addition PASSED                                    [100%]

============================== 1 passed in 0.00s ===============================
```

> [!TIP]
> Write tests in the **Arrange – Act – Assert** shape: *arrange* the input, *act* by calling the code under test, *assert* on the result. One test should check **one behaviour**, so that its name tells us what broke.

### `pytest` vs `python -m pytest`

Both run the same tests, but `python -m pytest` also puts the **current folder** on `sys.path`. This matters for the usual layout, where the code is in the project folder and the tests are in a `tests/` folder:

<!-- fresh -->

```python
# calc.py
def add(a, b):
    return a + b
```

```python
# tests/test_calc.py
from calc import add

def test_add():
    assert add(2, 3) == 5
```

```bash
pytest
```

Output:

```text
tests/test_calc.py:2: in <module>
    from calc import add
E   ModuleNotFoundError: No module named 'calc'
=========================== short test summary info ============================
ERROR tests/test_calc.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.00s ===============================
```

```bash
python -m pytest
```

Output:

```text
tests/test_calc.py .                                                     [100%]

============================== 1 passed in 0.00s ===============================
```

Plain `pytest` only adds the folder of the **test file** (`tests/`) to the path, so `calc.py` is not found. Two permanent fixes: put an (even empty) `conftest.py` next to `calc.py` (pytest then adds that folder), or write `pythonpath = .` in `pytest.ini`.

<details>
<summary>AssertionError in Python and how PyTest handles it</summary>

In Python, an `AssertionError` is raised when an assertion statement fails. An assertion statement is a way to test if a condition is true, and if it is not, it raises an `AssertionError` with an optional error message. For example:

```python
assert 2 + 2 == 5, "Math is broken!"
# second argument is the error message to be displayed when the assertion fails
```

This will raise an `AssertionError` with the message "Math is broken!" because the condition `2 + 2 == 5` is false.

As `AssertionError` is an Exception subclass, it interrupts the current execution flow unless handled. However, when running tests with PyTest, it catches the `AssertionError` and reports it as a test failure instead of terminating the entire test suite. This allows PyTest to continue running other tests even if one test fails, providing a comprehensive report of all test results at the end of the test run.

A code example of how PyTest handles `AssertionError`:

<!-- fresh -->

```python
# test_example.py
def test_example1():
    assert 2 + 2 == 5, "Addition is broken!"
    assert 3 * 3 == 8, "Multiplication is broken!"

def test_example2():
    assert 1 - 1 == 0, "Subtraction is broken!"
    assert 4 / 2 == 1, "Division is broken!"
```

```bash
pytest test_example.py
```

Output:

```text
test_example.py FF                                                       [100%]

=================================== FAILURES ===================================
________________________________ test_example1 _________________________________

    def test_example1():
>       assert 2 + 2 == 5, "Addition is broken!"
E       AssertionError: Addition is broken!
E       assert (2 + 2) == 5

test_example.py:3: AssertionError
________________________________ test_example2 _________________________________

    def test_example2():
        assert 1 - 1 == 0, "Subtraction is broken!"
>       assert 4 / 2 == 1, "Division is broken!"
E       AssertionError: Division is broken!
E       assert (4 / 2) == 1

test_example.py:8: AssertionError
=========================== short test summary info ============================
FAILED test_example.py::test_example1 - AssertionError: Addition is broken!
FAILED test_example.py::test_example2 - AssertionError: Division is broken!
============================== 2 failed in 0.00s ===============================
```

As we can notice pytest stops executing the current test function after the first failed assertion (the second assertion of `test_example1` is never evaluated), but continues executing other test functions, so we see all the failed tests in one run. The `>` marks the line that failed and the `E` lines are the explanation.

**PyTest internally rewrites assert statements to extract expressions and values, which is why it can display detailed failure messages without requiring manual logging.** The message of the assert (`"Addition is broken!"`) is only an extra: the line `assert (2 + 2) == 5` is produced by pytest itself.

</details>

### Reading a failure

Because pytest rewrites `assert`, a plain `assert a == b` is enough: it shows **what differs**, for lists, strings and dictionaries too (no `assertEqual` family of methods is needed, unlike `unittest`):

<!-- fresh -->

```python
# test_diff.py
def test_list():
    assert [1, 2, 3, 4] == [1, 2, 5, 4]

def test_str():
    assert "hello world" == "hello there"

def test_dict():
    assert {"a": 1, "b": 2} == {"a": 1, "b": 3}
```

```bash
pytest test_diff.py
```

Output:

```text
E       assert [1, 2, 3, 4] == [1, 2, 5, 4]
E
E         At index 2 diff: 3 != 5
...
E       AssertionError: assert 'hello world' == 'hello there'
E
E         - hello there
E         + hello world
...
E       AssertionError: assert {'a': 1, 'b': 2} == {'a': 1, 'b': 3}
E
E         Omitting 1 identical items, use -vv to show
E         Differing items:
E         {'b': 2} != {'b': 3}
...
============================== 3 failed in 0.00s ===============================
```

## Test Classes

In addition to writing test functions, we can also organize our tests into test classes. A test class is a way to group related tests together and can be useful for organizing larger test suites. Test classes should be named starting with `Test` and should not have an `__init__` method, as pytest handles the instantiation of test classes automatically. Here is an example of a test class in PyTest:

<!-- fresh -->

```python
# test_example.py
class TestMathOperations:
    def test_addition(self):
        assert 2 + 3 == 5
        assert -1 + 1 == 0
        assert 0 + 0 == 0
    def test_subtraction(self):
        assert 5 - 2 == 2  # incorrect assertion to demonstrate failure
        assert 0 - 1 == -1
        assert 0 - 0 == 0
```

In this example, we have a test class `TestMathOperations` that contains two test methods: `test_addition` and `test_subtraction`. Each test method contains assertions to verify the correctness of the corresponding mathematical operations. When we run the tests, PyTest will automatically discover the test class and execute all the test methods within it, providing a structured way to organize our tests.

```bash
pytest test_example.py
```

Output:

```text
collected 2 items

test_example.py .F                                                       [100%]

=================================== FAILURES ===================================
_____________________ TestMathOperations.test_subtraction ______________________

self = <test_example.TestMathOperations object at 0xADDR>

    def test_subtraction(self):
>       assert 5 - 2 == 2  # incorrect assertion to demonstrate failure
        ^^^^^^^^^^^^^^^^^
E       assert (5 - 2) == 2

test_example.py:8: AssertionError
=========================== short test summary info ============================
FAILED test_example.py::TestMathOperations::test_subtraction - assert (5 - 2)...
========================= 1 failed, 1 passed in 0.00s ==========================
```

In this output, we can see that the `test_addition` method passed successfully (`.`), while the `test_subtraction` method failed (`F`) due to an assertion error. PyTest provides detailed information about the failure, including the file name, line number, and the specific assertion that failed. This allows us to quickly identify and fix issues in our code.

> [!IMPORTANT]
> A class is only a **group**. pytest creates a **new object of the class for every test method**, so instance attributes are *not* shared between the tests (`self.count += 1` in two methods starts from the same value each time). Tests must not depend on each other or on their order; share setup with [fixtures](10-pytest-features.md#fixtures) instead.

## Testing exceptions and floating-point numbers

Two things are awkward with a plain `assert`:

- **"This code must raise an error"**: use `pytest.raises` as a context manager. The test passes only if the exception is raised inside the `with` block; `match` checks the message with a regular expression and `excinfo` gives access to the exception.
- **Floating-point numbers**: `0.1 + 0.2` is not exactly `0.3` in binary arithmetic, so compare with `pytest.approx`.

<!-- fresh -->

```python
# test_special.py
import pytest

def test_float_plain():
    assert 0.1 + 0.2 == 0.3

def test_float_approx():
    assert 0.1 + 0.2 == pytest.approx(0.3)

def test_raises():
    with pytest.raises(ZeroDivisionError):
        1 / 0

def test_raises_match():
    with pytest.raises(ValueError, match="invalid literal") as excinfo:
        int("abc")
    assert "abc" in str(excinfo.value)

def test_raises_but_nothing_is_raised():
    with pytest.raises(ZeroDivisionError):
        1 / 1
```

```bash
pytest test_special.py
```

Output:

```text
test_special.py F...F                                                    [100%]
...
E       assert (0.1 + 0.2) == 0.3
...
E       Failed: DID NOT RAISE ZeroDivisionError
...
========================= 2 failed, 3 passed in 0.00s ==========================
```

## PyTest Workflow

To truly understand how to use PyTest effectively, it's important to understand the typical workflow of pytest execution. The workflow typically involves the following steps:

1. **Test Discovery**: PyTest automatically discovers test files, classes, and functions based on the naming conventions we discussed earlier. It searches for files that match the specified patterns (e.g., `test_*.py` or `*_test.py`) and identifies test classes and functions within those files.
2. **Test Collection**: Once the test files are found, PyTest **imports** them and collects the test cases into a list of test items (one for every test function, method and parameter set). Importing means that the code at the top level of a test file runs *now*, before any test starts. **If an error occurs here (for example a failing import or a top-level statement that raises), pytest reports it as a collection error and stops without running any test.**
3. **Test Execution**: PyTest executes the collected test cases one by one. For each test, the fixtures it needs are set up first; then the test function runs; then the fixtures are torn down. During execution, it evaluates the assertions in each test function and records the results (pass, fail, and other possible outcomes).
4. **Test Reporting**: After all tests have been executed, PyTest generates a test report that summarizes the results of the test run. The report includes information about the number of tests that passed, failed, or encountered errors, as well as details about any failures or errors that occurred during the test execution.

Example of error outside the method/function being tested:

<!-- fresh -->

```python
# test_example.py
def test_example():
    x = 0
    assert x == 0, "Value is not zero"

y = 1/0   # runs while the file is imported, not inside a test
```

```bash
pytest test_example.py
```

Output:

```text
collected 0 items / 1 error

==================================== ERRORS ====================================
_________________________ ERROR collecting test_example.py _________________________
test_example.py:6: in <module>
    y = 1/0   # runs while the file is imported, not inside a test
        ^^^
E   ZeroDivisionError: division by zero
=========================== short test summary info ============================
ERROR test_example.py - ZeroDivisionError: division by zero
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.00s ===============================
```

Note `collected 0 items`: `test_example` itself was **not run**, even though it is correct. This explanation assumes that we have basic understanding of how python code is executed: the body of a module (and of a class) is executed top to bottom when it is imported, while the body of a function runs only when the function is called. So if these things are not clear, please refer to some basic python tutorial before proceeding further.

### Failure vs error, and the exit code

An **F** (*failed*) means an assertion in the test was false. An **E** (*error*) means something went wrong **around** the test, for example in a fixture that the test needs:

<!-- fresh -->

```python
# test_fixture_error.py
import pytest

@pytest.fixture
def broken():
    raise RuntimeError("cannot set up")

def test_uses_broken(broken):
    assert True
```

```bash
pytest test_fixture_error.py
```

Output:

```text
test_fixture_error.py E                                                  [100%]

==================================== ERRORS ====================================
______________________ ERROR at setup of test_uses_broken ______________________
...
E       RuntimeError: cannot set up
...
ERROR test_fixture_error.py::test_uses_broken - RuntimeError: cannot set up
=============================== 1 error in 0.00s ===============================
```

The one-letter progress marks and the exit code that `pytest` returns to the shell (used by CI to decide if a build passed):

| Mark | Meaning |
| --- | --- |
| `.` | passed |
| `F` | failed (an assertion or exception inside the test) |
| `E` | error (in a fixture / setup / teardown; an error while *collecting* is reported as `ERROR collecting ...` instead) |
| `s` | skipped |
| `x` / `X` | expected failure / unexpectedly passed |

| Exit code | Meaning |
| --- | --- |
| 0 | all tests passed |
| 1 | some tests failed |
| 2 | the run was interrupted (a collection error, or Ctrl-C) |
| 3 | internal error in pytest |
| 4 | pytest was used wrongly (for example an unknown option) |
| 5 | no tests were collected |

## Conclusion

These were the basics of writing and running tests using PyTest. In the next sections, we will explore more advanced features of PyTest, such as fixtures, parameterization, and test discovery options.

## Practice questions

<details>
<summary>1. A file is called <code>checks.py</code> and contains <code>def test_a(): assert True</code>. What does <code>pytest</code> report?</summary>

`no tests ran` (exit code 5). The file name does not match `test_*.py` / `*_test.py`, so it is not collected.

</details>

<details>
<summary>2. A test file has a <code>raise</code> statement at the top level (outside any function). Which tests run?</summary>

None. The error happens while the file is imported (collection), pytest reports `1 error during collection`, and the whole run is interrupted with exit code 2.

</details>

<details>
<summary>3. Difference between a failed test and a test with an error?</summary>

*Failed*: the test body ran and an assertion (or the code under test) failed. *Error*: the test could not run properly, e.g. its fixture raised during setup.

</details>

<details>
<summary>4. Why is <code>assert 0.1 + 0.2 == 0.3</code> a bad test, and what is the fix?</summary>

Binary floating point cannot store 0.1 and 0.2 exactly, so the sum is `0.30000000000000004`. Use `assert 0.1 + 0.2 == pytest.approx(0.3)`.

</details>
