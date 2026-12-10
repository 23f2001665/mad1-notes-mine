# Testing

Now that we have seen the basics of backend + frontend development, we built applications, but didn’t focus on verifying them. Now it's time to learn about testing. Testing is an essential part of software development that helps ensure the quality and reliability of your code. In this section, we will cover the basics of testing, including different types of tests and how to write tests for your applications.

A test is a small program that **runs your code with a known input and checks that the result is what you expect**. The value of a test suite is not that it proves the code is perfect (it cannot), but that it tells you **within seconds** when a change broke something that used to work.

> [!NOTE]
> The code in these notes was run for real (pytest 9, coverage.py 7, Flask 3.1, Python 3.13) and every `Output` block is what the tools printed. [`verify_week10_claims.py`](verify_week10_claims.py) repeats those runs and compares them with the notes. A block whose first line is a comment such as `# test_grade.py` is a file: save it under that name to follow along.

## Classification of Tests

Process of testing can be classified into different types based on different criteria. These classifications are independent dimensions — a test can belong to multiple categories from different bases at once. For example, one test can be a *dynamic*, *black-box*, *unit*, *regression* test at the same time. Here are some common classifications of tests:

| Based on | Question it answers | Types |
| --- | --- | --- |
| Execution of code | Do we run the code? | static, dynamic |
| Access of code | Can the tester see the code? | white-box, black-box, grey-box |
| Coverage | How much of the code did the tests run? | statement, branch, condition, path, function |
| Scope | How big is the thing under test? | unit, integration, system, acceptance |
| Purpose | What are we checking? | functional, non-functional (performance, security, usability), regression |

### Based on Execution of Code

- **Static Testing**: This type of testing involves analyzing the code without executing it. It includes techniques like code reviews, static code analysis, and linting. Static testing helps identify potential issues in the code, such as syntax errors, coding standards violations, and security vulnerabilities. Examples of tools: `flake8` / `ruff` (linting), `mypy` (type checking).
- **Dynamic Testing**: This type of testing involves executing the code and observing its behavior. Dynamic testing includes techniques like unit testing, integration testing, system testing, and acceptance testing. Dynamic testing helps identify issues that may arise during runtime, such as logic errors, performance issues, and compatibility problems.

### Based on Access of Code

- **White-box Testing**: This type of testing involves testing the internal structure and logic of the code. Testers have access to the source code and can design test cases based on the code's implementation. White-box testing helps identify issues related to code coverage, such as untested paths and conditions. It also helps identify issues related to code quality, such as code complexity and maintainability.
- **Black-box Testing**: This type of testing involves testing the functionality of the code without having access to the source code. Testers only have knowledge of the input and output of the code and design test cases based on the requirements and specifications. Black-box testing helps identify issues related to user experience and system behavior.
- **Grey-box Testing**: This type of testing is a combination of white-box and black-box testing. Testers have partial access to the source code and can design test cases based on both the internal structure and the functionality of the code. Grey-box testing helps identify issues that may not be easily detected through either white-box or black-box testing alone.

### Based on Coverage

Coverage tells us **how much of the code the tests executed**. It is a white-box measure. Each kind of coverage asks a stricter question than the one before:

- **Statement Coverage**: did we run every line of code at least once?
- **Branch Coverage**: did we run every possible branch in the code at least once? Every `if` must be taken **both ways** (true and false), even if the `False` side has no code of its own.
- **Condition Coverage**: did we evaluate every condition in the code to both true and false at least once? In `a and b`, the *conditions* are `a` and `b` separately; the *decision* is the whole `a and b`.
- **Path Coverage**: did we run every possible path through the code at least once? A path is one complete route from the start to the end of the function.
- **Function Coverage**: did we run every function or method in the code at least once?

Let us see the difference with a small function (the course's `coverage` tool is introduced in [the Flask testing note](10-pytest-flask-integration.md#intro-to-coveragepy-for-measuring-test-coverage)):

```python
# grade.py
def grade(marks, attended):
    result = "fail"
    if marks >= 40 and attended:
        result = "pass"
    return result
```

One test that only follows the `"pass"` route:

```python
# test_grade.py
from grade import grade

def test_pass():
    assert grade(50, True) == "pass"
```

```bash
coverage run --branch -m pytest -q
```

```bash
coverage report -m --include=grade.py
```

Output:

```text
Name       Stmts   Miss Branch BrPart  Cover   Missing
------------------------------------------------------
grade.py       5      0      2      1    86%   4->6
------------------------------------------------------
TOTAL          5      0      2      1    86%
```

All 5 statements ran (`Miss` is 0, so **statement coverage is 100%**), but the `if` was never *false*: `4->6` means "the jump from line 4 to line 6 never happened". That is a **partial branch** (`BrPart`), so the branch coverage is lower. Adding a test that makes the `if` false closes the gap:

```python
# test_grade.py
from grade import grade

def test_pass():
    assert grade(50, True) == "pass"

def test_fail_low_marks():
    assert grade(10, False) == "fail"
```

```bash
coverage run --branch -m pytest -q
```

```bash
coverage report -m --include=grade.py
```

Output:

```text
Name       Stmts   Miss Branch BrPart  Cover   Missing
------------------------------------------------------
grade.py       5      0      2      0   100%
------------------------------------------------------
TOTAL          5      0      2      0   100%
```

Branch coverage is now 100%, **but condition coverage is not**. `and` is *short-circuiting*: when `marks >= 40` is false, `attended` is never evaluated. The script below records every value each condition took:

```python
# condition_demo.py
seen = {"marks >= 40": set(), "attended": set()}

def cond(name, value):
    seen[name].add(value)
    return value

def grade(marks, attended):
    result = "fail"
    if cond("marks >= 40", marks >= 40) and cond("attended", attended):
        result = "pass"
    return result

grade(50, True)
grade(10, False)
for name, values in seen.items():
    print(f"{name:12} was {sorted(values)}")
grade(50, False)
print("after grade(50, False):", {n: sorted(v) for n, v in seen.items()})
```

```bash
python condition_demo.py
```

Output:

```text
marks >= 40  was [False, True]
attended     was [True]
after grade(50, False): {'marks >= 40': [False, True], 'attended': [False, True]}
```

The two tests of `test_grade.py` never made `attended` false; only a third input, `grade(50, False)`, does. **Condition coverage can ask for more tests than branch coverage.** (`coverage.py` measures statements and branches only; it does not measure condition or path coverage.)

**Path coverage** counts routes, and the number of routes multiplies. Two independent `if` statements give 4 paths, but two tests can already give 100% branch coverage:

```python
# price.py
def price(age, member):
    total = 100
    if age < 12:
        total -= 30
    if member:
        total -= 10
    return total
```

```python
# test_price.py
from price import price

def test_child_member():
    assert price(5, True) == 60

def test_adult_non_member():
    assert price(30, False) == 100
```

```bash
coverage run --branch -m pytest -q test_price.py
```

```bash
coverage report -m --include=price.py
```

Output:

```text
Name       Stmts   Miss Branch BrPart  Cover   Missing
------------------------------------------------------
price.py       7      0      4      0   100%
------------------------------------------------------
TOTAL          7      0      4      0   100%
```

Yet the paths *child, not a member* (`price(5, False)` = 70) and *adult member* (`price(30, True)` = 90) were never run. With `n` independent decisions there are `2**n` paths, and a loop adds a new path for every possible number of iterations, so **full path coverage is usually impossible**; teams settle for statement + branch coverage plus good test inputs.

> [!WARNING]
> 100% coverage means *every line ran*, **not** that every line was *checked*. A test with no `assert` still gives coverage. Treat coverage as a tool for finding **untested** code, not as a proof that the code is correct.

### Based on Scope

How much of the application is under test at once:

- **Unit Testing**: This type of testing focuses on testing small, isolated units of code, such as functions or methods. Unit tests are typically written by developers and are used to ensure that individual components of the code work as expected. They are fast (milliseconds) and do not need a database or a network.
- **Integration Testing**: This type of testing focuses on testing the interactions between different components of the code. Integration tests are used to ensure that different parts of the code work together correctly (for example, a Flask route together with its database).
- **System Testing**: This type of testing focuses on testing the entire system as a whole. System tests are used to ensure that the system meets the specified requirements and behaves as expected in a real-world environment.
- **Acceptance Testing**: This type of testing focuses on testing the system from the perspective of the end user. Acceptance tests are used to ensure that the system meets the needs and expectations of the users and is ready for deployment. This type of testing often involves user validation (e.g., beta testing and feedback collection).

Usually a project has **many unit tests, fewer integration tests and very few end-to-end (system) tests**: the higher up, the slower, the more fragile and the more expensive a test is.

### Based on Purpose

What we want to learn from the test (this is a different question from the *size* of the thing tested):

- **Functional Testing**: does the feature do what the specification says? (log in with the right password, get the right invoice total)
- **Non-functional Testing**: how well does it do it? **Performance Testing** focuses on the speed and scalability of the system under different conditions and is used to find bottlenecks; **security testing** looks for vulnerabilities; **usability testing** checks how easy the system is to use.
- **Regression Testing**: This type of testing focuses on testing the system after changes have been made to ensure that existing functionality has not been broken. Regression tests are used to identify and fix any issues that may arise due to code changes or updates. Every test you keep and re-run after a change is a regression test: the **whole point of an automated suite** is cheap regression testing.

## A Few More Things To Note

- **Test-Driven Development (TDD)**: This is a software development approach where tests are written before the actual code is implemented. TDD helps ensure that the code is designed to meet the specified requirements and encourages developers to write clean and maintainable code. The cycle is **red** (write a test, see it fail) → **green** (write the least code that passes) → **refactor** (clean up, tests stay green).
- **Continuous Integration (CI)**: This is a practice where code changes are automatically tested and integrated into the main codebase. CI helps ensure that code changes do not introduce new issues and allows for faster feedback and collaboration among developers. We’ll explore this in more detail later when discussing DevOps.
- **Test Doubles (Mocking and Stubbing)**: These are techniques used in testing to replace an external dependency (the network, the clock, an e-mail service) with something simple that we control. They help isolate the code being tested and allow for more controlled testing scenarios. The three common kinds are in the table below.
- **Test Automation**: This is the practice of using software tools to automate the execution of tests. Test automation helps improve the efficiency and effectiveness of testing by allowing tests to be run quickly and consistently. There are various tools available for test automation, such as Selenium for web applications and JUnit for Java applications.
- **Test Frameworks**: These are software frameworks that provide a structured approach to writing and executing tests. Test frameworks help organize tests, provide assertions for validating test results, and offer features for test reporting and debugging. Some popular test frameworks include Jest for JavaScript, JUnit for Java, and PyTest for Python.

The three common kinds of test double:

| Double | What it does | What the test checks |
| --- | --- | --- |
| Stub | returns **fixed data** | the **result** of our code |
| Mock | **records how it was called** | the **interaction**: was it called? how many times? with what arguments? |
| Fake | a simple but **working** replacement (e.g. an in-memory database) | the result, with realistic behaviour |

### Stub vs mock with `unittest.mock`

Python ships the tools for test doubles in the standard library (`unittest.mock`). The function below must never call the real network in a unit test:

```python
# test_doubles.py
from unittest.mock import Mock, patch


def fetch_temperature(city):                 # imagine a real HTTP request here
    raise RuntimeError("no network in unit tests")


def describe(city):
    return "hot" if fetch_temperature(city) >= 30 else "mild"


def register(email, mailer):
    mailer.send(email, "Welcome!")


def test_stub_returns_fixed_data():
    # patch() replaces the name for the duration of the `with` block
    with patch(f"{__name__}.fetch_temperature", return_value=35):
        assert describe("Chennai") == "hot"


def test_mock_checks_the_interaction():
    mailer = Mock()                          # accepts any call and remembers it
    register("asha@example.com", mailer)
    mailer.send.assert_called_once_with("asha@example.com", "Welcome!")
    assert mailer.send.call_count == 1


def test_without_the_double_the_real_function_runs():
    try:
        describe("Chennai")
    except RuntimeError as e:
        assert str(e) == "no network in unit tests"
```

```bash
pytest test_doubles.py -v
```

Output:

```text
collecting ... collected 3 items

test_doubles.py::test_stub_returns_fixed_data PASSED                     [ 33%]
test_doubles.py::test_mock_checks_the_interaction PASSED                 [ 66%]
test_doubles.py::test_without_the_double_the_real_function_runs PASSED   [100%]

============================== 3 passed in 0.01s ===============================
```

`patch` must replace the name **where it is looked up** (here, in the module that calls `fetch_temperature`), not where it was defined. The `pytest-mock` plugin offers the same thing as a `mocker` fixture that undoes the patch automatically.

## Tools for testing

We can test at various levels of the software development process, and there are many tools available for testing. Here are some popular tools for testing:

| Level | Tools |
| --- | --- |
| Unit Testing | Jest (JavaScript), JUnit (Java), PyTest and `unittest` (Python) |
| API Testing | Postman, Insomnia, REST Assured, Thunder Client, curl scripts |
| End-to-End Testing | Selenium, Cypress, Playwright |
| Performance Testing | JMeter, Gatling, LoadRunner |
| Continuous Integration | Jenkins, Travis CI, CircleCI, GitHub Actions |

> [!NOTE]
> **Pytest.** In the next section, we will narrow down our focus to unit testing and learn how to write unit tests using PyTest, a popular testing framework for Python.

## Practice questions

<details>
<summary>1. A function has one <code>if</code> with no <code>else</code>. One test makes the condition true. Which coverage is 100% and which is not?</summary>

Statement coverage is 100% (every line ran). Branch coverage is not: the *false* branch (jumping over the body) was never taken.

</details>

<details>
<summary>2. <code>if a and b:</code> is tested with (a=True, b=True) and (a=False, b=False). Is condition coverage complete?</summary>

No. In the second test `b` is not evaluated because `a` is false (short-circuit), so `b` was never seen as `False`. Branch coverage, however, is complete: the `if` was taken both ways.

</details>

<details>
<summary>3. Is a test that calls the function and never asserts anything useful?</summary>

It counts for coverage and catches crashes, but it cannot catch a *wrong result*. A test must **check** something.

</details>

<details>
<summary>4. Mock or stub: "the test fails if the e-mail was sent twice"?</summary>

A **mock**: it verifies the interaction (how many times, with which arguments). A stub only supplies data.

</details>
