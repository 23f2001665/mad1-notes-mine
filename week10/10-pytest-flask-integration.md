# Pytest Flask Integration

Since we already covered the basics of Pytest and its important features, we can now focus on how to use Pytest for testing Flask applications. Flask is a popular web framework for Python, and Pytest provides powerful tools for testing Flask applications effectively.

In this section, we will cover the following topics:

0. Intro to generators and yield
1. Setting up a Flask application for testing
2. Writing unit tests for Flask routes and views
3. Frontend Testing with BeautifulSoup
4. Intro to Coverage.py for measuring test coverage

> [!NOTE]
> The whole application of this note (about 40 lines) is written out below, and every command was run for real with Flask 3.1, Flask-SQLAlchemy 3.1 and pytest 9. A block whose first line is a comment such as `# app.py` is a file: save all of them in one folder and the commands work. [`verify_week10_claims.py`](verify_week10_claims.py) replays them. Install what is needed with:

```bash
pip install flask flask-sqlalchemy pytest beautifulsoup4 coverage
```

## Intro to generators and yield

Generators are a special type of functions that mark the execution state as pending and can be resumed later. A function that contains `yield` does not run when we call it: it returns a *generator*, and the body runs **up to the next `yield`** each time we ask for the next value. This is useful for our testing purposes as we can use generators to set up and tear down our test environment efficiently. First, a generator on its own:

<!-- fresh -->

```python
# generator_demo.py
def gen():
    print("setup")
    yield 42
    print("teardown")

g = gen()          # nothing is printed yet: the body has not started
print(next(g))     # runs up to the yield: prints "setup", then the value
try:
    next(g)        # resumes after the yield: prints "teardown", then the generator ends
except StopIteration:
    print("finished")
```

```bash
python generator_demo.py
```

Output:

```text
setup
42
teardown
finished
```

That is exactly how pytest treats a fixture that contains `yield`: it **calls `next()` once before the test** (setup), gives the yielded value to the test, and **calls `next()` again after the test** (teardown). Unlike `return` which exits the function immediately, `yield` allows the function to pause and resume, making it ideal for setting up and tearing down test environments in a clean and efficient manner. The teardown runs even when the test fails.

```python
import pytest
from app import create_app, db
from config import TestingConfig

@pytest.fixture
def app():
    app = create_app(TestingConfig)   # Create a Flask app instance with the testing configuration
    ctx = app.app_context()           # Create an application context
    ctx.push()                        # Push the application context
    db.create_all()                   # setup: empty tables

    yield app                         # the test runs here, with the app

    db.session.remove()               # teardown, after the test
    db.drop_all()
    db.engine.dispose()               # close the in-memory connection
    ctx.pop()                         # Pop the application context after the test is done
```

In this example, we define a fixture `app` that sets up a Flask application for testing. We create an instance of the Flask app with a testing configuration, push the application context and create the tables. The `yield` statement hands the app to the test, and after the test is done, we drop the tables, close the connection and pop the application context to clean up. (Without `dispose()` Python may print `ResourceWarning: unclosed database` for the in-memory connection of every finished test.) (`with app.app_context():` around the `yield` does the same thing and is the form used in the final `conftest.py` below.)

> [!NOTE]
> **Why is a context needed?** In Flask, certain operations require an application context to be active, while others require a request context. The application context provides access to the Flask application instance and its configuration (`current_app`, and the database session of Flask-SQLAlchemy), while the request context provides access to the current request and its data (`request`, `session`). When testing Flask applications, we often need to interact with the application and its resources, which is why we push an application context in our test setup.
>
> - `app.test_client().get(...)` does **not** need us to push anything: for every request the client creates (and removes) the contexts itself.
> - But code in the **test itself** that uses the database (`User.query.count()`), `current_app` or `url_for` does need a context. The demo below shows the three situations:

<!-- fresh -->

```python
# context_demo.py
from flask import Flask, url_for

app = Flask(__name__)

@app.route("/hello")
def hello():
    return "hi"

try:
    url_for("hello")                      # no context at all
except RuntimeError as e:
    print("1:", str(e).splitlines()[0])

with app.app_context():                   # an application context is not enough ...
    try:
        url_for("hello")
    except RuntimeError as e:
        print("2:", str(e)[:56])

with app.test_request_context():          # ... a request context is
    print("3:", url_for("hello"))
```

```bash
python context_demo.py
```

Output:

```text
1: Working outside of application context.
2: Unable to build URLs outside an active request without '
3: /hello
```

(In case 2, `url_for` works with only an application context if we also configure `SERVER_NAME`, because Flask then knows the host name to build a full URL with.)

## Setting up a Flask application for testing

To set up a Flask application for testing, we need to create a test configuration that allows us to run our tests without affecting the production environment. This typically involves creating a separate configuration file for testing and configuring the Flask app to use this configuration when running tests. The pattern that makes this easy is the **application factory**: a function `create_app(config)` that builds a *new* app every time it is called, so every test can get its own.

Here's an example of how to set up a Flask application for testing:

<!-- fresh -->

```python
# config.py
class Config:
    TESTING = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///production.db"


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"   # a fresh database that lives only in memory
```

```python
# app.py
from flask import Flask, jsonify, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

from config import Config

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)

    @app.route("/")
    def home():
        return render_template("home.html", users=User.query.order_by(User.name).all())

    @app.route("/api/users", methods=["GET", "POST"])
    def users():
        if request.method == "POST":
            data = request.get_json(silent=True) or {}
            name = data.get("name")
            if not name:
                return jsonify(error="name is required"), 400
            if User.query.filter_by(name=name).first():
                return jsonify(error="name already exists"), 409
            user = User(name=name)
            db.session.add(user)
            db.session.commit()
            return jsonify(id=user.id, name=user.name), 201
        return jsonify([{"id": u.id, "name": u.name} for u in User.query.order_by(User.id)])

    @app.route("/api/users/<int:user_id>")
    def one_user(user_id):
        user = db.session.get(User, user_id)
        if user is None:
            return jsonify(error="no such user"), 404
        return jsonify(id=user.id, name=user.name)

    @app.route("/add", methods=["POST"])
    def add_from_form():
        db.session.add(User(name=request.form["name"]))
        db.session.commit()
        return redirect(url_for("home"))

    return app
```

```html
<!-- templates/home.html -->
<!doctype html>
<title>Home</title>
<h1>Welcome to the Home Page</h1>
<ul id="users">
{% for u in users %}  <li class="user">{{ u.name }}</li>
{% endfor %}</ul>
```

In this example, we have a `Config` class that defines the default configuration for our Flask app, and a `TestingConfig` class that inherits from `Config` and overrides the necessary settings for testing. The `create_app` function takes a configuration **class** as an argument and creates a Flask app instance with the specified configuration (`from_object` also accepts a string such as `"config.TestingConfig"`, which is an *import path*; a bare word like `'testing'` is looked up as a module and fails with `ImportStringError`).

When we run our tests, we pass `TestingConfig` to be sure that our tests run in an isolated environment without affecting our production database or other resources. `sqlite:///:memory:` is a database that exists only inside the running process; Flask-SQLAlchemy keeps **one** connection for it, so the app, the test client and the test all see the same tables. The production file `production.db` is not touched: it is only created the first time a connection is opened with `Config`, never by the tests.

```python
# conftest.py
import pytest

from app import create_app, db
from config import TestingConfig


@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():       # an application context is active for the whole test
        db.create_all()           # setup: empty tables
        yield app                 # the test runs here
        db.session.remove()
        db.drop_all()             # teardown: throw everything away
        db.engine.dispose()       # close the in-memory connection


@pytest.fixture
def client(app):
    return app.test_client()
```

Because both fixtures use the default `function` scope, **every test gets a brand new app and an empty database**: tests cannot influence each other, and they can run in any order.

## Writing unit tests for Flask routes and views

After setting up our Flask application for testing, we can start writing tests for our routes and views. Strictly speaking, a test that sends a request through the test client and reads the database is an **integration test** (route + template + database working together); pure unit tests would call a plain Python function. Both are written the same way in pytest. Here's an example of how to write tests for Flask routes and views:

```python
# test_app.py
from bs4 import BeautifulSoup

from app import User, db


def test_home_route(client):
    response = client.get("/")                       # Send a GET request to the home route
    assert response.status_code == 200               # 200 (OK)
    assert b"Welcome to the Home Page" in response.data   # the body is bytes


def test_home_page_content(client):
    soup = BeautifulSoup(client.get("/").get_data(as_text=True), "html.parser")
    assert soup.find("h1").get_text(strip=True) == "Welcome to the Home Page"
    assert soup.select("li.user") == []              # nobody yet


def test_create_user_json(client):
    response = client.post("/api/users", json={"name": "Asha"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "name": "Asha"}
    assert User.query.count() == 1                   # the app context is active, so the database can be used


def test_duplicate_and_missing_name(client):
    client.post("/api/users", json={"name": "Asha"})
    assert client.post("/api/users", json={"name": "Asha"}).status_code == 409
    assert client.post("/api/users", json={}).status_code == 400


def test_form_post_redirects_and_shows_user(client):
    response = client.post("/add", data={"name": "Ravi"})
    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    page = client.post("/add", data={"name": "Mona"}, follow_redirects=True)
    names = [li.get_text() for li in BeautifulSoup(page.data, "html.parser").select("li.user")]
    assert names == ["Mona", "Ravi"]


def test_missing_user_is_404(client):
    assert client.get("/api/users/99").status_code == 404


def test_each_test_gets_an_empty_database(client):
    assert client.get("/api/users").get_json() == []
```

```bash
pytest -v
```

Output:

```text
collecting ... collected 7 items

test_app.py::test_home_route PASSED                                      [ 14%]
test_app.py::test_home_page_content PASSED                               [ 28%]
test_app.py::test_create_user_json PASSED                                [ 42%]
test_app.py::test_duplicate_and_missing_name PASSED                      [ 57%]
test_app.py::test_form_post_redirects_and_shows_user PASSED              [ 71%]
test_app.py::test_missing_user_is_404 PASSED                             [ 85%]
test_app.py::test_each_test_gets_an_empty_database PASSED                [100%]

============================== 7 passed in 0.00s ===============================
```

What each test shows:

| Test | What it teaches |
| --- | --- |
| `test_home_route` | `client.get(url)` returns a response with `.status_code`, `.data` (**bytes**), `.get_data(as_text=True)` (text) |
| `test_create_user_json` | `client.post(url, json={...})` sends a JSON body with the right `Content-Type`; `response.get_json()` parses a JSON reply |
| `test_duplicate_and_missing_name` | check the **error paths** too: 409 for a duplicate, 400 for a missing field |
| `test_form_post_redirects_and_shows_user` | `client.post(url, data={...})` sends a form; without `follow_redirects=True` we see the **302** and its `Location` header, with it we get the page the user would land on |
| `test_each_test_gets_an_empty_database` | the fixtures give every test a fresh database, so the users created by the other tests are gone |

> [!NOTE]
> **`app.test_client`.** The `app.test_client()` method in Flask is used to create a test client for the Flask application. This test client allows us to simulate HTTP requests to our Flask app without having to run the server. It provides methods for sending GET, POST, PUT, DELETE, and other types of HTTP requests, and it returns a response object that we can use to assert the expected behavior of our routes and views during testing.
>
> **app_context vs request_context:**
>
> - `app_context`: This context provides access to the Flask application instance and its configuration. It is necessary for operations that require access to the application, such as database interactions or accessing app-level resources. In our `conftest.py` it is pushed in the fixture and popped after the test.
> - `request_context`: This context provides access to the current request and its data. It is necessary for operations that require access to the request, such as generating URLs with `url_for` or accessing request data. The test client pushes (and pops) one for every request it sends; to get one by hand in a test use `with app.test_request_context():`.

## Frontend Testing with BeautifulSoup

In addition to testing the backend routes and views of our Flask application, we can also perform frontend testing to ensure that the HTML content rendered by our views is correct. BeautifulSoup is a popular library for parsing HTML and XML documents, and it can be used to extract and verify specific elements from the rendered HTML during testing. We used it in the tests above; here is a brief introduction to BeautifulSoup:

> BeautifulSoup is a Python library that allows you to parse and navigate HTML and XML documents. It provides a simple and intuitive way to extract data from web pages, making it a popular choice for web scraping and frontend testing. With BeautifulSoup, you can easily find and manipulate elements in the HTML document using various methods and selectors.

It is a separate package (`pip install beautifulsoup4`, imported as `bs4`) and `"html.parser"` is the parser that ships with Python. The two methods we need most:

- `soup.find("h1")` returns the **first** matching element, or **`None`** if there is none.
- `soup.select("li.user")` takes a **CSS selector** and returns a **list** of all matching elements (an empty list if none).

```python
from bs4 import BeautifulSoup
def test_home_page_content(client):
    response = client.get('/') # Send a GET request to the home route
    assert response.status_code == 200 # Assert that the response status code is 200 (OK)
    data = response.get_data(as_text=True) # Get the response data as text
    soup = BeautifulSoup(data, 'html.parser') # Parse the HTML content using BeautifulSoup
    header = soup.find('h1') # Find the first <h1> element in the HTML
    assert header.text == 'Welcome to the Home Page' # Assert that the text of the <h1> element is correct
```

*Testing raw strings is brittle; parsing HTML (e.g., with BeautifulSoup) is more robust.* For example, `b"<h1>Welcome</h1>" in response.data` breaks when someone adds a CSS class to the tag, while `soup.find("h1").get_text(strip=True)` does not.

In this example, we send a GET request to the home route and parse the HTML content of the response using BeautifulSoup. We then find the first `<h1>` element in the HTML and assert that its text matches the expected value. This allows us to verify that the frontend content rendered by our Flask view is correct and meets our expectations.

> [!WARNING]
> `soup.find(...)` returns `None` when nothing matches, so `soup.find("h1").text` raises `AttributeError: 'NoneType' object has no attribute 'text'` and the test **errors** instead of giving a useful assertion message. When the element might be missing, check it first: `assert soup.find("h1") is not None`.

## Intro to Coverage.py for measuring test coverage

Coverage.py is a tool for measuring code coverage in Python applications. It helps us understand how much of our code is being tested by our test suite, and it can identify areas of our code that are not being tested. This is important for ensuring that our tests are comprehensive and that we have confidence in the quality of our code (the kinds of coverage are explained in [the testing note](10-testing.md#based-on-coverage)). Here's a brief introduction to using Coverage.py for measuring test coverage in a Flask application:

To use Coverage.py, we first need to install it using pip or uv:

```bash
pip install coverage
```

Once we have Coverage.py installed, we can run our tests with coverage measurement enabled. We can use the following command to run our tests and generate a coverage report (`--branch` also measures branches, `--omit` leaves the test files themselves out of the report):

```bash
coverage run --branch -m pytest -q
```

```bash
coverage report -m --omit="test_*,conftest.py"
```

Output:

```text
Name        Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------
app.py         40      1      8      1    96%   44
config.py       6      0      0      0   100%
-------------------------------------------------------
TOTAL          46      1      8      1    96%
```

In this example, we use the `coverage run` command to execute our tests with coverage measurement enabled. The `-m pytest` option tells Coverage.py to run our tests using pytest. After the tests have completed, we use the `coverage report` command to generate a coverage report, and the `-m` option adds the **Missing** column: the line numbers that were never executed. This allows us to identify any areas of our code that are not being tested and to improve our test coverage accordingly.

Line 44 of `app.py` is `return jsonify(id=user.id, name=user.name)` in `one_user`: no test fetched an **existing** user. The `BrPart` column says that one branch (the `if user is None` being false) was never taken. One more test closes the gap:

```python
# test_more.py
def test_existing_user_is_found(client):
    client.post("/api/users", json={"name": "Asha"})
    response = client.get("/api/users/1")
    assert response.status_code == 200
    assert response.get_json() == {"id": 1, "name": "Asha"}
```

```bash
coverage run --branch -m pytest -q
```

```bash
coverage report -m --omit="test_*,conftest.py"
```

Output:

```text
Name        Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------
app.py         40      0      8      0   100%
config.py       6      0      0      0   100%
-------------------------------------------------------
TOTAL          46      0      8      0   100%
```

Two other ways to use it: `coverage html` writes a folder `htmlcov/` with every source file, the executed lines in green and the missing ones in red; and the plugin `pytest-cov` (`pip install pytest-cov`) does everything in one command:

```bash
pytest --cov=app --cov-branch --cov-report=term-missing -q
```

Output:

```text
Name     Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------
app.py      40      0      8      0   100%
----------------------------------------------------
TOTAL       40      0      8      0   100%
8 passed in 0.00s
```

> [!WARNING]
> 100% coverage is not a goal in itself. It says that every line **ran**, not that the tests would notice a wrong result. Use the report to find forgotten code (error paths, `else` branches), then write tests that **assert** something about them.

## Conclusion

In this section, we have covered how to use Pytest for testing Flask applications. We learned about setting up a Flask application for testing (an application factory with a testing configuration and a fixture that gives every test a fresh app and database), writing tests for routes and views (status codes, JSON, forms and redirects, error paths), performing frontend testing with BeautifulSoup, and measuring test coverage with Coverage.py. By using these tools and techniques, we can ensure that our Flask applications are well-tested and reliable.

## Practice questions

<details>
<summary>1. A fixture does <code>yield app</code> and the test fails. Does the code after the <code>yield</code> still run?</summary>

Yes. pytest resumes the generator after the test whether the test passed, failed or raised, so the teardown (dropping the tables, popping the context) always runs.

</details>

<details>
<summary>2. Why does <code>User.query.count()</code> at the top of a test raise <code>RuntimeError: Working outside of application context</code>, while <code>client.get("/")</code> works?</summary>

The test client creates an application context for each request it sends. Code in the test body itself runs outside of those, so the test needs a fixture that pushes one (`with app.app_context(): yield app`).

</details>

<details>
<summary>3. Why is <code>sqlite:///:memory:</code> a good database for tests?</summary>

It is created empty for every app, it is fast, it never touches the real database file, and it disappears as soon as its connection is closed (at the latest when the program ends).

</details>

<details>
<summary>4. <code>soup.find("h1").text</code> fails with <code>AttributeError</code>. What does that tell us about the page?</summary>

`find` returned `None`: the response has no `<h1>` element (check the status code and the template).

</details>

### References

- [Flask: testing Flask applications](https://flask.palletsprojects.com/en/stable/testing/)
- [Flask: the application factory pattern](https://flask.palletsprojects.com/en/stable/patterns/appfactories/)
- [BeautifulSoup documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Coverage.py documentation](https://coverage.readthedocs.io/en/latest/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/en/latest/)
