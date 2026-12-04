# One-Page Revision: HTML, Jinja2, Flask, SQLAlchemy, REST, JavaScript, Theory and Numericals

> [!NOTE]
> **This page is not part of the main notes.** It is a single-file revision sheet for the topics below: every topic has the **rules**, a **short example whose output is shown**, and (where the papers asked it) the **past-year questions (PYQs) solved**. Every code block is **run** by [`verify_one_page_claims.py`](verify_one_page_claims.py) and its output is compared with the `Output:` block under it. Links at the end of each topic lead to the **full notes**. The longer 2-hour plan for the MAD I topics is [revision-notes.md](revision-notes.md).

## What the PYQs are, and what they ask

| Code | Paper | Subject |
| --- | --- | --- |
| **A25** | 3 Aug 2025 exam (its practice copy has the same questions) | Modern Application Development **II** |
| **Ap26** | 6 Apr 26 quiz | MAD II |
| **Au26** | 14 Aug 26 quiz | MAD II |
| J25, O25, M26, J26 | the four MAD I papers of [revision-notes.md](revision-notes.md) | MAD I |

The three new papers are **MAD II** papers, so they ask **JavaScript, promises, `fetch`, browser storage, Vue and Vuex**, a little REST theory and one security question. They contain **no** Jinja2, Flask, SQLAlchemy or numerical question. So the page is built like this:

| Your topic | Where the practice comes from |
| --- | --- |
| JavaScript | **the new papers** (about 20 questions solved in section 7) |
| REST / SSR vs CSR theory | **Ap26 Q5** and the security question **Ap26 Q1** |
| HTML, Jinja2, Flask, SQLAlchemy, RESTful, theory, numericals | the course notes and the **MAD I PYQs** (J25, O25, M26, J26), written as small checked exercises |
| Vue, Vue Router, Vuex (not on your list, but about half the marks of the MAD II papers) | [Appendix A](#appendix-a-vue-vue-router-and-vuex-pyqs) |

| # | Topic |
| --- | --- |
| [1](#1-html-basics-forms-and-tables) | HTML basics, forms, tables |
| [2](#2-jinja2-interpolation-and-string-templating) | Jinja2 interpolation and `string.Template` |
| [3](#3-jinja2-the-remaining-rules) | Jinja2: remaining rules |
| [4](#4-flask-routing-redirect-url_for-abort) | Flask routing, `redirect`, `url_for`, `abort` |
| [5](#5-sqlalchemy-model-query-relationship-update-delete) | SQLAlchemy |
| [6](#6-restful-apis-with-flask-restful) | RESTful APIs |
| [7](#7-javascript) | JavaScript |
| [8](#8-theory-do-it-yourself) | Theory |
| [9](#9-numericals) | Numericals |
| [A](#appendix-a-vue-vue-router-and-vuex-pyqs) | Appendix: Vue, Vue Router, Vuex PYQs |

---

## 1. HTML basics, forms and tables

**Rules**

- A page is `<!DOCTYPE html>` → `<html lang>` → `<head>` (`<meta charset>`, `<title>`, `<link>`) → `<body>`.
- **Block** elements (`div`, `p`, `h1`-`h6`, `form`, `table`, `ul`) start on a new line; **inline** elements (`span`, `a`, `strong`, `img`) stay in the line. **Void** elements have no closing tag: `img`, `br`, `hr`, `input`, `link`, `meta`.
- **Table:** `table` → `tr` (row) → `th` (header cell) / `td` (data cell). `thead`, `tbody`, `tfoot` group rows. **`colspan`** merges cells to the right, **`rowspan`** merges downwards, so a row that is "covered" by a `rowspan` has **fewer** cells.
- **Form:** `<form action="URL" method="get|post">`. The browser sends **only fields that have a `name`**. `get` puts the data in the URL (query string), `post` in the body. A `<label for="id">` is linked to the input with that `id`.

```html
<table border="1">
  <thead><tr><th>Name</th><th colspan="2">Marks</th></tr></thead>
  <tbody>
    <tr><td rowspan="2">Asha</td><td>Maths</td><td>80</td></tr>
    <tr><td>Physics</td><td>90</td></tr>
  </tbody>
  <tfoot><tr><td colspan="3">End of table</td></tr></tfoot>
</table>

<form id="f" action="/submit" method="post">
  <label for="n">Name</label>
  <input id="n" type="text" name="name" required>
  <input type="radio" name="gender" value="f"> F
  <input type="radio" name="gender" value="m"> M
  <input type="checkbox" name="fruit" value="apple"> Apple
  <input type="checkbox" name="fruit" value="cherry"> Cherry
  <select name="course">
    <option value="mad1">MAD I</option>
    <option>MAD II</option>
  </select>
  <textarea name="msg"></textarea>
  <input type="password" name="pw">
  <input type="text" value="no name">
  <input type="text" name="off" value="x" disabled>
  <button type="submit">Send</button>
</form>
```

The table has **3 columns** (the first row is `Name` + a header that spans two columns; `Asha` spans two rows, so the third row starts with `Physics` in column 2). The form, filled with `Asha`, radio `f`, **both** checkboxes ticked, the first option, `msg` = `hi` and `pw` = `s3`, sends:

Output:

```text
name=Asha
gender=f
fruit=apple
fruit=cherry
course=mad1
msg=hi
pw=s3
```

| Input | Sent when | Value sent |
| --- | --- | --- |
| `text`, `email`, `password`, `number`, `date`, `textarea` | has a `name` | what was typed (always a **string**) |
| `radio` | it is the **checked** one of its `name` group | its `value` |
| `checkbox` | **checked** (an unchecked box sends nothing) | its `value` (`on` if it has none) |
| `<select>` | has a `name` | the `value` of the chosen `<option>`, or its **text** if it has no `value` (`MAD II` above) |
| no `name`, or `disabled` | **never** | |

<details>
<summary>Traps and quick checks</summary>

- `method` accepts only `get` and `post`. `<button>` inside a form submits by default (`type="submit"`); `type="button"` does not; `type="reset"` clears the form.
- `required`, `minlength`, `pattern`, `type="email"` are checked **in the browser** before submitting; the server must still check again (a client can send anything with `curl`).
- `<th>` is bold and centred by default, `<td>` is not; `dd` in a description list `<dl>` is indented.
- `border`, `cellpadding`, `bgcolor` on `<table>` are old attributes; use CSS in real pages.
- More HTML PYQs (`dl`, block vs inline, `img` `alt`) are solved in [revision-notes.md, section 6](revision-notes.md#6-html-basics-p-h-a-img-link-table).

</details>

**Full notes:** [2-3 HTML basics](../week2/2-3-html-basics.md), [2-4 Elements](../week2/2-4-html-elements.md), [2-5 Tables](../week2/2-5-html-tables.md), [4-6 Forms](../week4/4-6-html-forms.md).

---

## 2. Jinja2 interpolation and string templating

**Rules**

| | `string.Template` | `jinja2.Template` |
| --- | --- | --- |
| Placeholder | `$name`, `${name}`, `$$` = a literal `$` | `{{ expression }}` |
| Fill with | `.substitute(...)` / `.safe_substitute(...)` | `.render(...)` |
| Missing value | `substitute` → **`KeyError`**; `safe_substitute` keeps the `$name` | prints **nothing** |
| Extra values | ignored | ignored |
| Attributes, logic, filters | none (`$user.name` only replaces `$user`) | yes |

- **Each engine ignores the other's syntax**, and a template is filled in **one pass**: a value that looks like a placeholder is **not** substituted again.
- In Jinja2: `{{ user.name }}` and `{{ user['name'] }}` both work for a dictionary; `{{ items[0] }}`; arithmetic `+ - * / // % **`; `~` joins strings; `|filter` transforms the value. A missing **variable** prints nothing, but an **attribute of a missing variable** raises `UndefinedError`.
- A plain `Template` does **not** escape HTML; Flask turns escaping on for HTML templates (section 3).

```python
from string import Template
from jinja2 import Template as J
from jinja2.exceptions import UndefinedError

t = Template("Hi $name, you owe $$${amount} (${name}s, $names)")
print(t.safe_substitute(name="Ann", amount=5))

try:
    Template("Hello $name, welcome to $city").substitute(name="Asha")
except KeyError as e:
    print("KeyError", e)
print(Template("Hello $name, welcome to $city").safe_substitute(name="Asha"))

user = {"name": "Asha", "marks": [80, 90]}
print(J("{{ user.name }} / {{ user['name'] }} / {{ user.marks[0] }}").render(user=user))
print(J("{{ 7 // 2 }} {{ 7 / 2 }} {{ 2 ** 3 }} {{ 'a' ~ 1 }} [{{ missing }}]").render())
print(J("{{ name|upper }} {{ name|length }} {{ price|round(2) }} {{ items|join('-') }}").render(name="asha", price=3.14159, items=[1, 2, 3]))
print(J("<b>{{ x }}</b>").render(x="<i>"))
try:
    J("{{ user.name }}").render()
except UndefinedError as e:
    print("UndefinedError", e)

print(Template("{{ name }} $name").safe_substitute(name="Z"))
print(J("{{ name }} $name").render(name="Z"))
```

Output:

```text
Hi Ann, you owe $5 (Anns, $names)
KeyError 'city'
Hello Asha, welcome to $city
Asha / Asha / 80
3 3.5 8 a1 []
ASHA 4 3.14 1-2-3
<b><i></b>
UndefinedError 'user' is undefined
{{ name }} Z
Z $name
```

**PYQs of this topic** (solved in [revision-notes.md, section 9](revision-notes.md#9-stringtemplate-and-jinja2-mixed-questions)): **J25 Q5** (which call raises `KeyError`: `template1.substitute(name='Alice')`), **O25 Q8** (Jinja2 inserts the *text* `name1`, the second pass finds no `$`, so no `KeyError`), **M26 Q16** (`safe_substitute` never raises), **J26 Q8**.

**Full notes:** [3-3 `string.Template`](../week3/3-3-string-templating.md), [3-4 Jinja2: variables](../week3/3-4-jinja2.md#variable-printing-or-interpolation), [comparison tables](../week3/3-4-jinja2.md#comparison-tables).

---

## 3. Jinja2: the remaining rules

**Rules (one line each)**

| Rule | Syntax | Notes |
| --- | --- | --- |
| Print / statement / comment | `{{ x }}`, `{% ... %}`, `{# ... #}` | a Jinja comment is **not** in the output; an HTML comment `<!-- {{ x }} -->` **is** (and is still evaluated) |
| Condition | `{% if %}...{% elif %}...{% else %}...{% endif %}` | `==` compares the whole value; `and`, `or`, `not`, `in` work; inline form `{{ "a" if x else "b" }}` |
| Loop | `{% for x in xs %}...{% else %}...{% endfor %}` | the `else` runs when the sequence is **empty**; **no `while`**, no `break` / `continue` |
| Loop variables | `loop.index` (from 1), `loop.index0`, `loop.revindex`, `loop.first`, `loop.last`, `loop.length`, `loop.cycle('a','b')` | only inside the loop |
| Tests | `is defined`, `is none`, `is even`, `is odd`, `is divisibleby(3)`, `is string` | `x is defined` is how to test a missing variable or key |
| Variables | `{% set x = 5 %}` | a `set` **inside a loop does not leak out**; use **`namespace`** to carry a value out |
| Whitespace | `{%- ... -%}` | the `-` strips the whitespace on that side of the tag |
| Escaping | `{{ x\|e }}`, `{{ x\|safe }}`, `{% raw %}...{% endraw %}` | autoescape is **on in Flask** for `.html` templates; `safe` only for text you trust |
| Macros | `{% macro box(text, color='red') %}...{% endmacro %}` | like a function; reuse with `{% from 'macros.html' import box %}` |
| Inheritance | `{% extends 'base.html' %}`, `{% block name %}...{% endblock %}`, `{{ super() }}` | the child **fills the blocks** of the parent; content outside a block in a child is ignored |
| Include | `{% include 'nav.html' %}` | pastes another template **with the current variables** |
| Filters | `upper lower title length join(sep) replace sum max first last default(v) sort reject select map(attribute=) selectattr groupby round safe` | chain them: `xs\|sort\|join(', ')` |

```python
from jinja2 import Environment, DictLoader, Template as J

env = Environment(loader=DictLoader({
    "base.html": "<title>{% block title %}Site{% endblock %}</title>|{% block body %}{% endblock %}|",
    "page.html": "{% extends 'base.html' %}{% block title %}{{ super() }} - Home{% endblock %}"
                 "{% block body %}Hello {{ name }}{% endblock %}",
    "nav.html": "[nav of {{ name }}]",
    "inc.html": "{% include 'nav.html' %} body",
    "macros.html": "{% macro box(text, color='red') %}<p class='{{ color }}'>{{ text }}</p>{% endmacro %}",
    "use.html": "{% from 'macros.html' import box %}{{ box('hi') }}{{ box('yo', 'blue') }}",
}))
print(env.get_template("page.html").render(name="Asha"))
print(env.get_template("inc.html").render(name="Asha"))
print(env.get_template("use.html").render())

rows = [{"n": "A", "m": 80}, {"n": "B", "m": 45}, {"n": "C"}]
src = """
{%- for r in rows %}
{{ loop.index }}/{{ loop.length }} {{ r.n }}: {% if r.m is not defined %}absent{% elif r.m >= 50 %}pass{% else %}fail{% endif %}{{ " (first)" if loop.first }}{{ " (last)" if loop.last }}
{%- endfor %}
"""
print(J(src).render(rows=rows).strip())
print(J("{% for x in xs %}{{ x }}{% else %}nothing{% endfor %}").render(xs=[]))
print(J("{% for x in 'abcd' %}{{ loop.cycle('odd', 'even') }} {% endfor %}").render())

print(J("{% set total = 0 %}{% for x in [1, 2, 3] %}{% set total = total + x %}{% endfor %}outside={{ total }}").render())
print(J("{% set ns = namespace(total=0) %}{% for x in [1, 2, 3] %}{% set ns.total = ns.total + x %}{% endfor %}namespace={{ ns.total }}").render())
print(repr(J("a {% if true %} b {% endif %} c").render()), repr(J("a {%- if true -%} b {%- endif -%} c").render()))

print(J("{{ 4 is even }} {{ 21 is divisibleby 7 }} {{ none is none }} {{ x is defined }} {{ 'a' in 'abc' }}").render())
e = Environment(autoescape=True)
print(e.from_string("{{ x }} | {{ x|safe }} | {{ x|e }}").render(x="<b>"))
print(J("{% raw %}{{ not evaluated }}{% endraw %} {# hidden #}").render())

data = [{"n": "Asha", "g": "A", "m": 80}, {"n": "Ravi", "g": "B", "m": 45}, {"n": "Mona", "g": "A", "m": 60}]
print(J("{{ data|map(attribute='n')|join(', ') }}").render(data=data))
print(J("{{ data|selectattr('m', 'gt', 50)|map(attribute='n')|list }}").render(data=data))
print(J("{{ data|sum(attribute='m') }} {{ data|map(attribute='m')|max }}").render(data=data))
print(J("{% for g, items in data|groupby('g') %}{{ g }}={{ items|length }} {% endfor %}").render(data=data))
print(J("{{ [5, 2, 8]|sort }} {{ [5, 2, 8]|sort(reverse=True) }} {{ [10, 3, 9, 8]|reject('even')|list }} {{ [10, 3, 9, 8]|select('even')|list }}").render())
print(J("{{ name|default('guest') }} {{ 0|default('zero') }} {{ ''|default('empty', true) }}").render())
```

Output:

```text
<title>Site - Home</title>|Hello Asha|
[nav of Asha] body
<p class='red'>hi</p><p class='blue'>yo</p>
1/3 A: pass (first)
2/3 B: fail
3/3 C: absent (last)
nothing
odd even odd even
outside=0
namespace=6
'a  b  c' 'abc'
True True True False True
&lt;b&gt; | <b> | &lt;b&gt;
{{ not evaluated }}
Asha, Ravi, Mona
['Asha', 'Mona']
185 80
A=2 B=1
[2, 5, 8] [8, 5, 2] [3, 9] [10, 8]
guest 0 empty
```

**PYQs of this topic** (all solved in [revision-notes.md, section 8](revision-notes.md#8-jinja2-variable-for-if-filters)): **M26 Q5** (`reject("even")` then `+2` gives `51117`), **M26 Q7** and **J26 Q14** (`|sort`, `|sort(reverse=True)`; `sl.sort()` returns `None`), **J26 Q16** (`set avg` inside the loop: **Kittu** is "Pass"), **O25 Q2** (`|length`, not `len`), **M26 Q6** (`"admin iitm" == "admin"` is false), **J25 Q6** (macro).

<details>
<summary>Traps</summary>

- `{% if x %}` with `x = 0` or `[]` is **false** (as in Python); `{{ 0|default('zero') }}` keeps `0` because only an **undefined** value is replaced (add `true` as the second argument to replace any false value).
- Variables set in a **child** template outside a block, and `set` inside a loop, are not visible where you expect; keep logic in Python and pass the result.
- `{% include %}` and `{% extends %}` look the file up in `templates/` by name; `{% extends %}` must be the **first** tag of the child.
- Never render a template **written by a user**; user input goes in as **data**.

</details>

**Full notes:** [3-4 Jinja2](../week3/3-4-jinja2.md): [control structures](../week3/3-4-jinja2.md#control-structures), [loop variables](../week3/3-4-jinja2.md#special-loop-vars), [scope, `set`, `namespace`](../week3/3-4-jinja2.md#scope-reusable-blocks-and-variable-management), [macros](../week3/3-4-jinja2.md#macros-reusable-blocks), [whitespace and autoescape](../week3/3-4-jinja2.md#escaping-autoescaping-and-whitespace-control), [inheritance](../week3/3-4-jinja2.md#template-inheritance-extends--block), [includes](../week3/3-4-jinja2.md#includes), [filters](../week3/3-4-jinja2.md#filters).

---

## 4. Flask: routing, `redirect`, `url_for`, `abort`

**Rules**

- `@app.route("/path")` ties a URL pattern to a **view function**; the function's **name** is the *endpoint* used by `url_for`. The default `methods` is `["GET"]` (plus HEAD and OPTIONS); a request with another method gets **405**.
- A **path parameter** is written in the route: `<name>` (string, no `/`), `<int:id>`, `<float:x>`, `<path:p>`, `<uuid:u>`. A value that does not fit the converter gives **404**. A **query parameter** (`?page=2`) is **not** in the route: it is read with `request.args.get("page")` and is always a **string**.
- A **fixed** route (`/user/admin`) wins over a **variable** one (`/user/<name>`). A route written with a trailing slash (`/about/`) also answers `/about` (a **308** redirect); a route without it answers only `/contact` (the slash version is 404).
- **`url_for("endpoint", **values)`** builds the URL from the function name: route variables fill the path, **extra** arguments become the query string, `url_for("static", filename="x.css")` gives `/static/x.css`.
- **`redirect(url)`** returns a **302** with a `Location` header (`code=301` for a permanent move). **`abort(code)`** stops immediately with an HTTP error; `@app.errorhandler(code)` customises the page and **must return the status code too**.
- **`render_template("file.html", **vars)`** renders `templates/file.html` with Jinja2.

`templates/hello.html` (used by the `/hello/<name>` route; create it first):

```html
<h1>Hello {{ name }}</h1><a href="{{ url_for('home') }}">home</a> {{ request.path }}
```

```python
from flask import Flask, redirect, url_for, abort, request, render_template
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

@app.route("/")
def home():
    return "home"

@app.route("/user/<name>")                 # string converter: no "/" inside
def user(name):
    return f"user {name}"

@app.route("/user/admin")                  # the fixed text wins over <name>
def admin():
    return "admin panel"

@app.route("/post/<int:pid>")
def post(pid):
    if pid > 100:
        abort(404)                         # stops here
    return f"post {pid} ({type(pid).__name__})"

@app.route("/go-home")
def go_home():
    return redirect(url_for("home"))       # 302, Location: /

@app.route("/to-post")
def to_post():
    return redirect(url_for("post", pid=7, ref="mail"))   # ref is not in the route -> query string

@app.route("/secret")
def secret():
    abort(403)

@app.route("/login", methods=["GET", "POST"])
def login():
    return request.method

@app.route("/about/")
def about():
    return "about"

@app.route("/hello/<name>")
def hello(name):
    return render_template("hello.html", name=name)

@app.errorhandler(HTTPException)
def http_error(e):
    return f"{e.code} {e.name}", e.code    # return the status code as well

with app.test_request_context():
    print(url_for("home"), url_for("user", name="bob"), url_for("post", pid=3, page=2), url_for("static", filename="a.css"))

c = app.test_client()
for method, path in [("get", "/"), ("get", "/user/bob"), ("get", "/user/admin"), ("get", "/user/a/b"),
                     ("get", "/post/12"), ("get", "/post/abc"), ("get", "/post/500"),
                     ("get", "/go-home"), ("get", "/to-post"), ("get", "/secret"),
                     ("post", "/"), ("get", "/login"), ("post", "/login"),
                     ("get", "/about"), ("get", "/about/"), ("get", "/hello/Asha")]:
    r = getattr(c, method)(path)
    print(f"{method.upper():4} {path:12} {r.status_code} {r.headers.get('Location', '').replace('http://localhost', '') or r.get_data(as_text=True)}")
```

Output:

```text
/ /user/bob /post/3?page=2 /static/a.css
GET  /            200 home
GET  /user/bob    200 user bob
GET  /user/admin  200 admin panel
GET  /user/a/b    404 404 Not Found
GET  /post/12     200 post 12 (int)
GET  /post/abc    404 404 Not Found
GET  /post/500    404 404 Not Found
GET  /go-home     302 /
GET  /to-post     302 /post/7?ref=mail
GET  /secret      403 403 Forbidden
POST /            405 405 Method Not Allowed
GET  /login       200 GET
POST /login       200 POST
GET  /about       308 /about/
GET  /about/      200 about
GET  /hello/Asha  200 <h1>Hello Asha</h1><a href="/">home</a> /hello/Asha
```

**Order of events for a redirect:** the browser asks `/go-home` → the server answers `302` + `Location: /` → the browser makes a **second** request to `/` → the page is shown. `url_for` and `request` are available **inside templates** too.

**PYQs of this topic** (solved in [revision-notes.md, sections 11 and 13](revision-notes.md#11-flask-basics-app-url_map-path-and-query-parameters)): **M26 Q8** (`/post/abc123` with `<int:post_id>` is **404**), **J26 Q9** (`/user/admin` beats `/user/<name>`), **J26 Q10** (`/calculate/3/0.2` and `/calculate?v1=5&v2=2` are 404), **O25 Q5**, **J26 Q7** (query values are strings: `"5" * "2"` is a `TypeError`), **J25 Q7** (`url_for("login")` gives `/signin/user`), **J25 Q3** (`render_template`, decorator **above** `def`), **O25 Q16** (`methods=`, not `method=`).

<details>
<summary>Traps</summary>

- Forgetting `return` before `redirect(...)` does nothing; `abort()` raises, so nothing after it runs.
- `url_for` wants the **function name**, not the path; with a route variable missing it raises `BuildError`.
- A view must return a string, dict (JSON), `(body, status)` tuple or a `Response`; returning an `int` gives a 500.
- `app.run(port=5008)` serves `http://127.0.0.1:5008/` (the default port is 5000, scheme `http`).

</details>

**Full notes:** [4-3 Flask basics](../week4/4-3-flask-basics.md), [4-4 Templating](../week4/4-4-flask-templating.md), [4-5 `url_for`](../week4/4-5-more-flask-features.md#url-building-with-url_for), [redirect](../week4/4-5-more-flask-features.md#redirecting-requests), [errors and `abort`](../week4/4-5-more-flask-features.md#error-generation-handling-and-custom-error-pages), [4-7 `request`](../week4/4-7-request.md).

---

## 5. SQLAlchemy: model, query, relationship, update, delete

**Idea.** An **ORM** maps a **table to a Python class** and a **row to an object**. Flask-SQLAlchemy gives you `db.Model` (the base class), `db.Column` (a column) and `db.session` (the *unit of work*: changes are **collected in the session and written to the database only at `commit()`**).

**5.1 Model `User(id, name, status)`, create the table, add rows**

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"      # a file would be "sqlite:///users.db"
db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)           # integer primary key: numbered 1, 2, 3 ... by the database
    name = db.Column(db.String(50), nullable=False)         # NOT NULL
    status = db.Column(db.String(10), default="active")     # used when no status is given

    def __repr__(self):
        return f"<User {self.id} {self.name} {self.status}>"

with app.app_context():                                     # the session needs an application context
    db.create_all()                                         # CREATE TABLE IF NOT EXISTS (never changes an existing table)
    db.session.add_all([User(name="Asha"), User(name="Ravi", status="inactive"), User(name="Mona")])
    db.session.commit()
    print(User.query.all())
```

Output:

```text
[<User 1 Asha active>, <User 2 Ravi inactive>, <User 3 Mona active>]
```

**5.2 Basic queries** (the same `app` and `User`)

```python
with app.app_context():
    print(User.query.filter_by(name="Ravi").first())                        # first match or None
    print(User.query.filter_by(name="Zed").first())                         # no match: None, not an error
    print(db.session.get(User, 1))                                          # by primary key (older style: User.query.get(1))
    print(User.query.filter(User.status == "active", User.id > 1).all())    # several conditions are ANDed
    print(User.query.filter(User.name.like("%a")).all())                    # LIKE: names ending in a / A
    print(User.query.order_by(User.name.desc()).limit(2).all())
    print(User.query.filter_by(status="active").count())
    print(User.query.filter(User.id.in_([1, 3])).all())
    print(db.session.execute(db.select(User).where(User.status == "inactive")).scalars().all())   # 2.0 style
```

Output:

```text
<User 2 Ravi inactive>
None
<User 1 Asha active>
[<User 3 Mona active>]
[<User 1 Asha active>, <User 3 Mona active>]
[<User 2 Ravi inactive>, <User 3 Mona active>]
2
[<User 1 Asha active>, <User 3 Mona active>]
[<User 2 Ravi inactive>]
```

| Call | Returns |
| --- | --- |
| `.all()` | a list (possibly empty) |
| `.first()` | one object or `None` |
| `.get(pk)` / `db.session.get(Model, pk)` | one object or `None` |
| `.one()` | exactly one, otherwise an error |
| `.count()` | an integer |
| `.first_or_404()` / `.get_or_404(pk)` | the object, or an HTTP 404 (inside a view) |

**5.3 Update and delete**

```python
with app.app_context():
    u = db.session.get(User, 2)
    u.status = "active"                       # 1. change the attribute (the session notices)
    db.session.commit()                       # 2. commit: only now is it saved
    User.query.filter(User.name.like("M%")).update({"status": "inactive"})   # bulk UPDATE in one statement
    db.session.commit()
    print(User.query.all())

    db.session.delete(db.session.get(User, 3))        # mark one object for deletion
    User.query.filter_by(status="inactive").delete()   # bulk DELETE (nothing left to match)
    db.session.commit()
    print(User.query.count(), db.session.get(User, 3))
```

Output:

```text
[<User 1 Asha active>, <User 2 Ravi active>, <User 3 Mona inactive>]
2 None
```

- **Forgetting `commit()`** loses the change when the session ends. After an error (for example a duplicate in a `unique` column raises `IntegrityError` at commit) call **`db.session.rollback()`** before using the session again.
- Check for `None` before using the result of `.first()` / `get`: `None.status` is an `AttributeError`.
- Bulk `query.update()` / `.delete()` run in the **database only**: they do **not** load objects, so ORM cascades are **not** applied.

**5.4 Relationship, simplified**

A **foreign key** is a real **column** (`posts.user_id` holds a `users.id`). A **`relationship()`** is **not** a column: it is a Python convenience that lets you write `asha.posts` (a list) and `post.author` (an object) instead of joining by hand. **`back_populates`** names the attribute on the other side, so both sides stay in sync. The side that has the **foreign key is the "many" side**.

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    posts = db.relationship("Post", back_populates="author", cascade="all, delete-orphan")   # one user -> a LIST of posts

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))        # the real column (table user -> "user.id")
    author = db.relationship("User", back_populates="posts")          # many posts -> ONE user

with app.app_context():
    db.create_all()
    asha = User(name="Asha", posts=[Post(title="First"), Post(title="Second")])
    db.session.add(asha)                       # the posts are saved with her (cascade)
    db.session.commit()
    p = db.session.get(Post, 1)
    print(p.author.name, [x.title for x in asha.posts], p.user_id)
    db.session.add(Post(title="Third", author=asha))      # setting author fills user_id for you
    db.session.commit()
    print(len(asha.posts))
    db.session.delete(asha)                    # delete-orphan: her posts go with her
    db.session.commit()
    print(Post.query.count())
```

Output:

```text
Asha ['First', 'Second'] 1
3
0
```

| Relationship | Foreign key sits on | In code |
| --- | --- | --- |
| one-to-many (user → posts) | the **many** side (`Post.user_id`) | `relationship("Post")` on `User` |
| one-to-one (user → profile) | the child, with `unique=True` | `relationship("Profile", uselist=False)` |
| many-to-many (students ↔ courses) | a third **association table** with two foreign keys | `relationship("Course", secondary=enrolments)` |

By default related rows are loaded **lazily** (`asha.posts` runs a second `SELECT` the first time it is used). Without `cascade="all, delete-orphan"`, deleting a user does **not** delete the posts: their `user_id` is set to `NULL`.

**Full notes:** [5-1 Flask-SQLAlchemy basics](../week5/5-flask-sqlalchemy-basics.md), [querying](../week5/5-flask-sqlalchemy-querying.md), [update and delete](../week5/5-flask-sqlalchemy-update-and-delete.md), [relationships part 1](../week5/5-flask-sqlalchemy-relationship-part-1.md), [part 2 (many-to-many)](../week5/5-flask-sqlalchemy-relationships-part-2.md).

---

## 6. RESTful APIs with Flask-RESTful

**Rules**

- A REST API exposes **resources** as **URLs (nouns)**, and the **HTTP method** says what to do. Two URL shapes: the **collection** `/items` and one **item** `/items/5`. Data travels as **JSON**, the **status code** tells the outcome.
- **Setup:** `pip install flask-restful`; `api = Api(app)`; one **class per resource** that subclasses `Resource`, with **one method per HTTP verb**; `api.add_resource(Class, "/url")`. A verb with no method gets **405**. Returning a dict makes JSON; `return body, status` sets the status.

**Semantics of the methods**

| Method | Meaning (CRUD) | Collection `/items` | One item `/items/5` | **Safe** (changes nothing) | **Idempotent** (repeating = same state) | Success code |
| --- | --- | --- | --- | --- | --- | --- |
| **GET** | read | list | one | yes | yes | 200 |
| **POST** | create (the server picks the id) | add a new item | not used | no | **no** (each call creates another) | **201** |
| **PUT** | replace a whole item | not used | replace item 5 | no | **yes** | 200 or 204 |
| **PATCH** | change part of an item | not used | change some fields | no | not guaranteed | 200 |
| **DELETE** | remove | not used | remove item 5 | no | **yes** (the *state* is the same; a second call may answer 404) | **204** (no body) |

```python
from flask import Flask
from flask_restful import Api, Resource, abort

app = Flask(__name__)
api = Api(app)
items = {1: "pen", 2: "book"}

class ItemList(Resource):                       # the collection: /items
    def get(self):
        return items                            # a dict becomes JSON
    def post(self):
        new_id = max(items) + 1
        items[new_id] = "new"
        return {"id": new_id}, 201              # (body, status)

class Item(Resource):                           # one item: /items/<id>
    def get(self, item_id):
        if item_id not in items:
            abort(404, message="no such item")
        return {item_id: items[item_id]}
    def put(self, item_id):
        items[item_id] = "replaced"
        return {item_id: items[item_id]}
    def delete(self, item_id):
        items.pop(item_id, None)
        return "", 204

api.add_resource(ItemList, "/items")
api.add_resource(Item, "/items/<int:item_id>")

c = app.test_client()
def show(method, path):
    r = getattr(c, method)(path)
    print(method.upper(), path, r.status_code, r.get_data(as_text=True).strip())

show("get", "/items")
show("post", "/items"); show("post", "/items")           # twice: two new items
print(len(items))
show("put", "/items/1"); show("put", "/items/1")          # twice: same state
show("delete", "/items/2"); show("delete", "/items/2")    # twice: same state
show("post", "/items/1")
show("get", "/items/9")
print(items)
```

Output:

```text
GET /items 200 {"1": "pen", "2": "book"}
POST /items 201 {"id": 3}
POST /items 201 {"id": 4}
4
PUT /items/1 200 {"1": "replaced"}
PUT /items/1 200 {"1": "replaced"}
DELETE /items/2 204
DELETE /items/2 204
POST /items/1 405 {"message": "The method is not allowed for the requested URL."}
GET /items/9 404 {"message": "no such item"}
{1: 'replaced', 3: 'new', 4: 'new'}
```

(JSON turns the integer keys into strings. `POST` twice added **two** items; `PUT` and `DELETE` twice left the same state.)

**Parsing the request (`reqparse`) and shaping the response (`marshal_with`)**

- `reqparse.RequestParser().add_argument(name, type=, required=, default=, choices=, help=, location=)` **validates the input**. `parse_args()` raises **400** with `{"message": {"field": help}}` when an argument is missing, has the wrong type or is not in `choices`. By default the arguments are read from the **JSON body**; use `location="args"` (query string) or `location="form"` for the others.
- `fields` + `@marshal_with(fields)` **shape the output**: only the listed fields are sent (a hidden `secret` never leaks), `attribute=` maps a differently named attribute, and the result is always the same JSON structure. It formats **everything the method returns**, so raise errors with `abort(...)` (as above) instead of returning an error dict.

```python
from flask import Flask
from flask_restful import Api, Resource, reqparse, fields, marshal_with

app = Flask(__name__)
api = Api(app)

parser = reqparse.RequestParser()
parser.add_argument("name", type=str, required=True, help="name is required")
parser.add_argument("qty", type=int, default=1, help="qty must be an integer")
parser.add_argument("kind", choices=("pen", "book"), help="kind must be pen or book")

item_fields = {                                          # the shape of the response
    "id": fields.Integer,
    "label": fields.String(attribute="name"),            # read .name, publish it as "label"
    "qty": fields.Integer,
}

class Row:                                               # stands in for a database object
    def __init__(self, id, name, qty):
        self.id, self.name, self.qty, self.secret = id, name, qty, "hidden"

class ItemApi(Resource):
    @marshal_with(item_fields)
    def post(self):
        args = parser.parse_args()                       # 400 automatically if invalid
        return Row(7, args["name"], args["qty"])

api.add_resource(ItemApi, "/items")
c = app.test_client()
for body in [{"name": "pen"}, {"name": "pen", "qty": 3, "kind": "book"}, {"qty": 2}, {"name": "pen", "qty": "abc"}, {"name": "pen", "kind": "pencil"}]:
    r = c.post("/items", json=body)
    print(body, "->", r.status_code, r.get_json())
r = c.post("/items", data={"name": "pen"})
print("form data ->", r.status_code)
```

Output:

```text
{'name': 'pen'} -> 200 {'id': 7, 'label': 'pen', 'qty': 1}
{'name': 'pen', 'qty': 3, 'kind': 'book'} -> 200 {'id': 7, 'label': 'pen', 'qty': 3}
{'qty': 2} -> 400 {'message': {'name': 'name is required'}}
{'name': 'pen', 'qty': 'abc'} -> 400 {'message': {'qty': 'qty must be an integer'}}
{'name': 'pen', 'kind': 'pencil'} -> 400 {'message': {'kind': 'kind must be pen or book'}}
form data -> 415
```

| Status | Meaning | Typical use |
| --- | --- | --- |
| 200 / 201 / 204 | OK / Created / No Content | GET, PUT / POST / DELETE |
| 400 | Bad Request | the input failed validation |
| 401 / 403 | not logged in / not allowed | authentication / authorisation |
| 404 | Not Found | no such resource |
| 405 | Method Not Allowed | the resource has no method for this verb |
| 415 | Unsupported Media Type | the body is not JSON (the parser looked for JSON) |
| 500 | Internal Server Error | a bug on the server |

**REST principles** are in [section 8.5](#85-rest-principles). `reqparse` is **deprecated** (marshmallow or pydantic are the modern choice) but it is what the course uses.

**The login route of Ap26 Q1.** The backend builds the SQL with an f-string and compares the plain password, and the frontend gets back only a message, no token. Answer **D (all three problems)**. The first one is easy to demonstrate:

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (email TEXT, password TEXT)")
db.execute("INSERT INTO users VALUES ('asha@x.in', 'secret')")

email, password = "x' OR '1'='1' --", "anything"                     # what an attacker types
bad = f"SELECT * FROM users WHERE email = '{email}' AND password = '{password}'"
print(bool(db.execute(bad).fetchall()))                              # f-string SQL: the attacker logs in
print(bool(db.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password)).fetchall()))   # placeholders: no
```

Output:

```text
True
False
```

The fixes: **parameterised queries** (placeholders `?` or the ORM), store only a **hash** of the password (`werkzeug.security.generate_password_hash`) and compare with `check_password_hash`, and return a **token** (JWT) that the client sends in the `Authorization: Bearer <token>` header. **Au26 Q9** (JWT): a token is validated by **any** server without a per-user session in memory (A), is sent as `Authorization: Bearer <token>` (B) and `get_jwt_identity()` reads the identity stored in it (C); session cookies need **shared** storage to scale across servers, so D is false.

**Full notes:** [6-1 REST, constraints, idempotency](../week6/6-Rest-APIs.md#rest-constraints), [6-2 Flask-RESTful](../week6/6-flask-restful-basics.md): [resources and methods](../week6/6-flask-restful-basics.md#resource-classes-and-http-methods), [request parsing](../week6/6-flask-restful-basics.md#request-parsing), [`marshal` and `marshal_with`](../week6/6-flask-restful-basics.md#marshal-and-marshal_with).

---

## 7. JavaScript

JavaScript runs in the **browser** (and in Node.js, which has **no** `document` or `window`). The `js` blocks below were run in Node, the `html` blocks in a real browser (Chromium); each shows its output.

**7.1 Variables and types**

```js
let count = 1;                  // can be re-assigned, block-scoped
const PI = 3.14;                // cannot be re-assigned (a const object can still change inside)
var old = "legacy";             // function-scoped and hoisted: avoid
count = count + 1;
console.log(count, typeof count, typeof "s", typeof true, typeof undefined, typeof null, typeof [], typeof {}, typeof (() => 1));
console.log(`count * 2 = ${count * 2}`);                 // template literal: ${ } holds an expression
console.log("5" + 3, "5" - 3, 5 == "5", 5 === "5", 0.1 + 0.2 === 0.3, 1 / 0);
try { PI = 3; } catch (e) { console.log(e.name + ": " + e.message); }
const arr = [1]; arr.push(2);
console.log(arr, Boolean(0), Boolean("0"), Boolean([]), Boolean(null), Boolean(NaN));
```

Output:

```text
2 number string boolean undefined object object object function
count * 2 = 4
53 2 true false false Infinity
TypeError: Assignment to constant variable.
[ 1, 2 ] false true true false false
```

`+` with a string **joins** (`"5" + 3` is `"53"`), `-` converts to numbers (`2`); `==` converts types, **`===` does not** (use it); `typeof null` is `"object"` (an old quirk); false values are `false, 0, "", null, undefined, NaN`, while `"0"` and `[]` are **true**.

**7.2 Loops**

```js
for (let i = 0; i < 3; i++) { if (i === 1) continue; console.log("for", i); }
let n = 3; while (n > 0) { n--; }               console.log("while", n);
let k = 0; do { k++; } while (k < 3);           console.log("do-while", k);
for (const x of ["a", "b"]) console.log("of", x);                    // the VALUES of an array
for (const key in ["a", "b"]) console.log("in", key, typeof key);    // the INDEXES, as strings
for (const key in { x: 1, y: 2 }) console.log("in", key);            // the KEYS of an object
const nums = [1, 2, 3, 4];
console.log(nums.map(x => x * 2), nums.filter(x => x % 2 === 0), nums.reduce((acc, x) => acc + x, 0));
nums.forEach((x, i) => { if (i === 0) console.log("forEach", x, i); });
```

Output:

```text
for 0
for 2
while 0
do-while 3
of a
of b
in 0 string
in 1 string
in x
in y
[ 2, 4, 6, 8 ] [ 2, 4 ] 10
forEach 1 0
```

**7.3 Functions**

```js
function add(a, b = 10) { return a + b; }          // declaration (hoisted), default parameter
const mul = function (a, b) { return a * b; };      // function expression
const square = x => x * x;                          // arrow function
console.log(add(1), add(1, 2), add(1, 2, 3), mul(3, 4), square(5));     // an extra argument is ignored
console.log(add("a"), typeof add);
function counter() { let c = 0; return () => ++c; }   // closure: the inner function remembers c
const next = counter(); next();
console.log(next());
const obj = { val: 42, regular() { return this.val; } };
console.log(obj.regular());
```

Output:

```text
11 3 3 12 25
a10 function
2
42
```

**7.4 Events (`onclick`, hover)**

```html
<button id="b" onclick="greet('onclick attribute')">Click me</button>
<p id="hover" onmouseover="this.textContent = 'mouse is over'" onmouseout="this.textContent = 'mouse left'">Hover me</p>
<div id="out"></div>
<script>
  function greet(source) {
    document.getElementById("out").textContent = "hello from " + source;
  }
  const b = document.getElementById("b");
  b.addEventListener("click", function (event) {
    console.log(event.type, event.target.id);            // the event object: type and the element clicked
  });
  b.addEventListener("click", () => console.log("second listener"));   // several listeners are allowed
</script>
```

After one click on the button and then moving the mouse onto and off the paragraph, the page shows:

Output:

```text
console: click b
console: second listener
#out: hello from onclick attribute
#hover while over: mouse is over
#hover after leaving: mouse left
```

| Event | Fires when |
| --- | --- |
| `click`, `dblclick` | the element is clicked |
| `mouseover` / `mouseout` | the pointer enters / leaves (**hover**) |
| `input` / `change` | the value changes (every key / when leaving the field) |
| `submit` | a form is submitted (`event.preventDefault()` cancels it) |
| `keydown` | a key is pressed |
| `DOMContentLoaded` / `load` | the HTML is parsed / everything is loaded |

Three ways to attach a handler: the HTML attribute `onclick="..."`, the property `el.onclick = fn` (**only one**: a new assignment replaces the old), and `el.addEventListener("click", fn)` (**many**, preferred).

**7.5 Output and input in the browser**

```html
<input id="name" value="Asha">
<button id="go" onclick="run()">Run</button>
<p id="out"></p>
<script>
  function run() {
    const typed = document.getElementById("name").value;     // an input's value is always a string
    const age = prompt("Age?", "20");                        // the text typed, or null on Cancel
    const ok = confirm("Show it?");                          // true on OK, false on Cancel
    console.log("typed:", typed, typeof age, ok);            // output to the DevTools console
    if (ok) {
      document.getElementById("out").textContent = "Hello " + typed + ", next year " + (Number(age) + 1);
    }
    alert("done");                                           // modal box: blocks until OK
  }
</script>
```

With the dialogs answered `30` / OK / OK:

Output:

```text
dialog prompt: Age?
dialog confirm: Show it?
dialog alert: done
console: typed: Asha string true
#out: Hello Asha, next year 31
```

| To... | Use |
| --- | --- |
| show a message to the developer | `console.log(x)` (also `console.error`, `console.table`) |
| show a pop-up message | `alert(text)` |
| ask the user for text / yes-no | `prompt(question, default)` (a **string** or `null`) / `confirm(question)` (`true` / `false`) |
| change the page | `el.textContent = text` (safe), `el.innerHTML = html` (parses HTML: never with user text) |
| read an input | `input.value` (a **string**: wrap in `Number(...)` for arithmetic) |

**7.6 Promises, `async` / `await`, and the order of output**

A **Promise** is a value that arrives **later** (pending → fulfilled or rejected). `.then(f)` runs `f` when it is fulfilled, `.catch(g)` when it is rejected; `await p` pauses **only the `async` function** until `p` settles, and the code after the call keeps running. **Order rule:** all synchronous code first, then **promise callbacks (microtasks)**, then **timers (`setTimeout`, macrotasks)**, even with a delay of `0`.

```js
// Au26 Q4: order of output
console.log("A");
setTimeout(() => console.log("B"), 0);
Promise.resolve().then(() => console.log("C"));
console.log("D");
```

Output:

```text
A
D
C
B
```

```js
// Au26 Q6: where does await pause?
async function fetchData() {
  console.log("1");
  const result = await new Promise((resolve) => {
    setTimeout(() => resolve("done"), 100);
    console.log("2");
  });
  console.log("3:", result);
}
fetchData();
console.log("4");
```

Output:

```text
1
2
4
3: done
```

(The paper uses a 1000 ms timer; the order is the same. `1` and `2` are printed synchronously, then `fetchData` pauses at `await`, so `4` comes before `3: done`.)

```js
// A25 Q9: a chain; a throw skips the following .then and goes to .catch (timers shortened from 2000/1000/1500 ms)
const promise1 = new Promise((resolve) => setTimeout(() => resolve("The cat sleeps"), 20));
promise1
  .then((result) => { console.log(result); return new Promise((resolve) => setTimeout(() => resolve("Rain falls gently"), 10)); })
  .then((result) => { console.log(result); return new Promise((resolve) => setTimeout(() => resolve("Books gather dust"), 15)); })
  .then((result) => { console.log(result); throw new Error("Coffee grows cold"); })
  .then((result) => { console.log("Stars shine bright"); })
  .catch((error) => { console.log("Caught:", error.message); });
```

Output:

```text
The cat sleeps
Rain falls gently
Books gather dust
Caught: Coffee grows cold
```

```js
// Ap26 Q4: a rejected await goes to catch, and the function returns the rejected value
function task(value) {
  return new Promise((resolve, reject) => {
    if (value > 5) { resolve(value + 2); } else { reject(value - 2); }
  });
}
async function execute() {
  try {
    const a = await task(7);        // 9
    const b = await task(a - 4);    // task(5) rejects with 3
    return a + b;
  } catch (err) {
    return err;                     // 3
  }
}
execute().then(result => console.log(result));
```

Output:

```text
3
```

**`fetch`** returns a **Promise**: it must be awaited (**Au26 Q3**). Without `await`, `response` is a Promise, `response.ok` is `undefined`, so `!response.ok` is true and the function **always throws**:

```js
// the stub below plays the server so that the example runs without a network
globalThis.fetch = () => Promise.resolve({ ok: true, json: async () => ({ name: "Asha" }) });

async function getUserBuggy() {
  const response = fetch("https://api.example.com/user/1");     // missing await
  if (!response.ok) { throw new Error("Request failed"); }
  const data = await response.json();
  console.log(data.name);
}
async function getUser() {
  const response = await fetch("https://api.example.com/user/1");
  if (!response.ok) { throw new Error("Request failed"); }
  const data = await response.json();
  console.log(data.name);
}
getUserBuggy().catch(e => console.log("buggy:", e.message));
getUser();
```

Output:

```text
buggy: Request failed
Asha
```

Also: `fetch` does **not** reject on HTTP 404 or 500 (check `response.ok`), and `response.json()` is **another** Promise.

**Sending JSON with `fetch` (A25 Q2).** The body must be a **string** and the **`Content-Type: application/json`** header tells the server how to read it:

```js
const data = { name: "Aditya", score: 95 };
fetch("/api/submit", {
  method: "POST",
  headers: { "Content-Type": "application/json" },     // the header that is necessary
  body: JSON.stringify(data),
});
```

Against a Flask view that calls `request.get_json()`, the request with the header gives **200** and `{'name': 'Aditya', 'score': 95}`; the same request **without** the header (the string body is then sent as `text/plain`) gives **415 Unsupported Media Type**. `multipart/form-data` is for file/form uploads and `application/text` is not a real type. `Accept: */*` is optional.

**7.7 Copies, `this`, `dataset`, storage**

```js
// Au26 Q5 and Ap26 Q10: spread {...x} is a SHALLOW copy
const settings = { theme: "light", layout: { sidebar: true } };
const copy = { ...settings };
copy.layout.sidebar = false;                  // the nested object is shared
console.log(settings.layout.sidebar);

const weapon = { name: "Sword", stats: { damage: 10 } };
const alias1 = weapon;                                              // the same object
const alias2 = { ...weapon };                                       // new top level, shared stats
const alias3 = { name: weapon.name, stats: { ...weapon.stats } };   // copied one level deeper
alias1.name = "Shield";
alias2.stats.damage = 99;
alias3.stats.damage = 42;
console.log(weapon.name, weapon.stats.damage, alias2.stats.damage, alias3.stats.damage);
const deep = structuredClone(settings);                             // a real deep copy
deep.layout.sidebar = true;
console.log(settings.layout.sidebar, deep.layout.sidebar);

// Ap26 Q11: `this` of a regular function depends on HOW it is called; an arrow function keeps the `this` of where it was written
const o = {
  val: 42,
  outer: function () { const inner = () => { console.log(this.val); }; return inner; },
  alt: function () { console.log(this.val); },
};
const fn1 = o.outer(), fn2 = o.outer, fn3 = o.alt;
fn1(); fn2()(); fn3();

// A25 Q6: parseInt(undefined) is NaN, NaN || 0 is 0
const data = [{ name: "Alpha", score: 40 }, { name: "Beta", score: 30 }, { name: "Charlie", score: 50 }, { name: "Delta" }];
console.log(data.map(p => parseInt(p.score) || 0).filter(s => s >= 40).reduce((acc, s) => acc + s, 0));
```

Output:

```text
false
Shield 99 99 42
false true
42
undefined
undefined
90
```

A run in the browser (`html`) for the storage and `dataset` PYQs:

```html
<div class="card" data-price="499"><span id="title">Vue Book</span></div>
<script>
  const card = document.querySelector(".card");
  console.log(card.dataset.price, typeof card.dataset.price, Number(card.dataset.price) + 1);
  console.log(document.getElementById("title").innerText, document.querySelectorAll(".card").length);

  function addProduct(product) {
    let products = JSON.parse(localStorage.getItem("products")) || [];
    products.push(product);
    localStorage.setItem("products", JSON.stringify(products));
  }
  addProduct({ id: 3, name: "Tablet" }.name);              // pushes the string "Tablet"
  console.log(localStorage.getItem("products"));
</script>
```

On the **third** load of the page (it was refreshed twice):

Output:

```text
499 string 500
Vue Book 1
["Tablet","Tablet","Tablet"]
```

- **Au26 Q8:** `dataset.price` is `"499"` (a **string**; `Number(...)` converts), `innerText` reads the visible text, and `querySelectorAll` returns a **collection** (so A, B, C are true, D false). **Ap26 Q8:** `btn.dataset.id` is the **string** `"42"`; `data-action` is read with `dataset.action` or `getAttribute("data-action")`.
- **Au26 Q2:** `{ id: 3, name: "Tablet" }.name` is just the string `"Tablet"`, `localStorage` **survives reloads**, so after three loads it holds **three** entries (B).
- **A25 Q4:** `localStorage` has **no expiry** (kept after the browser is closed); `sessionStorage` lives for **one tab** (a new tab starts empty, so it is **not** shared across tabs); both store **string key-value pairs** (objects need `JSON.stringify`). Checked with two tabs: `localStorage` shared, `sessionStorage` not.
- **Au26 Q1:** `document.querySelector("h1")` in the Node REPL fails with **`ReferenceError: document is not defined`**: the DOM belongs to the browser, not to the JavaScript engine (B).

**JavaScript PYQ answers at a glance**

| PYQ | Answer | Why |
| --- | --- | --- |
| **Au26 Q1** | **B** | Node has no DOM APIs |
| **Au26 Q2** | **B** `['Tablet', 'Tablet', 'Tablet']` | `localStorage` persists across reloads |
| **Au26 Q3** | **B** | `fetch` without `await` returns a Promise |
| **Au26 Q4** | **C** `A D C B` | sync, then microtask, then timer |
| **Au26 Q5** | **B** (`false`) | spread is a shallow copy |
| **Au26 Q6** | **C** `1 2 4 3: done` | `await` pauses only `fetchData` |
| **Au26 Q8** | **A, B, C** | `dataset` strings; `innerText`; `querySelectorAll` returns a collection |
| **A25 Q2** | **A** | `Content-Type: application/json` |
| **A25 Q4** | **A, B, C** | `sessionStorage` is per tab |
| **A25 Q5** | **A, B, D** | an SPA routes **in the browser** (no server language needed); a PWA works offline through service workers and can be installed |
| **A25 Q6** | **B** (90) | `Delta` has no score: `NaN \|\| 0` is `0`; 40 + 50 |
| **A25 Q9** | **B** | a `throw` skips the next `.then` |
| **Ap26 Q4** | **D** (3) | the rejected value is returned by `catch` |
| **Ap26 Q8** | **B** | `dataset.id` is `"42"` |
| **Ap26 Q10** | **A** `Shield 99 99 42` | `alias1` is the same object; `alias2` shares `stats`; `alias3` copied `stats` |
| **Ap26 Q11** | **B** `42 undefined undefined` | a detached method loses `this` |
| **Ap26 Q9** | **B** | a *permalink* is a stable URL that identifies one resource |
| **Ap26 Q14** | **B, C, E** | a failed token is removed (B); the flag is `false` until the Promise settles (C); the Promise finishes even if the user navigates away (E). `localStorage` is **not** cleared by a refresh (A false) and persisting the token is what makes auto-login possible (D false) |
| **A25 Q3** | **B, C** | a `.vue` file has `<template>`, `<script>`, `<style>` and must be **compiled** (Vue CLI / Vite); the browser cannot import or load it directly |

**Full notes:** [8-1 JavaScript basics](../week8/8-javascript-basics.md), [8-2 DOM](../week8/8-basic-dom-manipulation.md) (events, `innerHTML` vs `textContent`), [8-3 async and the DOM](../week8/8-async-dom.md) (promises, `fetch`, storage), [8-4 client-side validation](../week8/8-client-validation.md).

---

## 8. Theory (do it yourself)

Read each table, **cover the right-hand columns and answer from memory**, then open the "Test yourself" box.

### 8.1 Scaling up and scaling out

| | **Scale up** (vertical) | **Scale out** (horizontal) |
| --- | --- | --- |
| What you do | make **one machine bigger** (more CPU, RAM, faster disk) | **add more machines** and share the load |
| Needs code changes? | no | yes: the app must work when **any** server answers (**stateless** servers, shared database or cache) |
| Limit | the biggest machine you can buy; a **single point of failure** | almost none; one failing server does not stop the service |
| Cost curve | gets expensive quickly at the top end | grows roughly linearly with cheap commodity machines |
| Consistency | easy (one database) | harder: data is replicated, see CAP and ACID vs BASE |
| Needs | nothing extra | a **load balancer** in front (spreads the requests) |
| Choose it when | the system is simple and under capacity; strong consistency (bank) matters | the hardware limit is reached; **high availability** and huge traffic are needed |

Real systems **start by scaling up** (simplest) and **scale out when growth demands it**. A session stored in one server's memory breaks scale-out (the next request may reach another server): this is why REST is **stateless** and why a **token** (JWT) is sent with every request.

### 8.2 Server-side vs client-side rendering

| | **Static** | **SSR** (server-side rendering) | **CSR** (client-side rendering) |
| --- | --- | --- | --- |
| Who builds the HTML | nobody: a ready file | the **server**, per request (Jinja2 in Flask) | the **browser**, with JavaScript, from JSON fetched from an API |
| First response | the page | the **complete page** | an **almost empty** HTML + JavaScript |
| Requests for one view | 1 | 1 | **2 or more** (page, then the API calls) |
| Search engines / first paint | best | good | weak unless extra work is done |
| Moving inside the app | a new page request | a new page request | no reload: only data is fetched (**SPA**) |
| Server load | lowest | **higher** (renders every page) | lower (sends data, the client renders) |
| Example in this course | `python -m http.server` | Flask + Jinja2 | Vue + a Flask-RESTful API |

**Ap26 Q5 (match)** and related words:

| Concept | Description | Match |
| --- | --- | --- |
| "Chatty" REST API | may need **several API calls to fill one view** | A → 2 |
| Limitation of REST as a query mechanism | the client **cannot say exactly which fields it needs** in one request (GraphQL fixes this) | B → 4 |
| JavaScript **hydration** | **static HTML is enhanced with event handlers** after the first load | C → 1 |
| **JAMstack** | decouples storage, logic and presentation using **APIs** (pre-built static pages + JavaScript + APIs) | D → 3 |

So **A→2, B→4, C→1, D→3** (option A of the paper). Over-fetching (the API sends more fields than needed) and under-fetching (one call is not enough) are the two faces of "chatty / fixed" responses.

### 8.3 Computer components compared (storage)

| | Register | Cache (SRAM) | RAM (DRAM) | SSD (flash) | HDD (magnetic disk) | Magnetic tape |
| --- | --- | --- | --- | --- | --- | --- |
| Where | **inside the CPU** | on / next to the CPU (L1, L2, L3) | memory modules | drive (no moving parts) | drive (spinning platters, moving head) | cartridge in a library / drive |
| Latency (order of magnitude) | **< 1 ns** | 1 ns (L1) to tens of ns (L3) | **~100 ns** | **~100 µs** | **~10 ms** | seconds to **minutes** (mount, then wind) |
| Typical capacity (course figures) | 10s to 100s of **bytes** | 0.1-1 MB | 0.1-10 GB | 1-100 GB | 0.1-10 TB | **tens of TB** per cartridge |
| Cost **per bit** | highest | very high | high | medium | low | **lowest** |
| Keeps data **without power**? | no | no | no (needs refresh) | **yes** | **yes** | **yes** |
| Access | random | random | random | random (by block) | random but **slow seeks** | **sequential only** |
| Used for | the values the CPU is working on | recently used data | running programs and their data | the OS, apps, databases | bulk files | **backups and archives** |

- **Order by speed (fastest first):** register > cache > RAM > SSD > HDD > tape. Going down that list the **latency grows**, the **capacity grows** and the **cost per bit falls**: the fast memories are small and expensive, the slow ones are big and cheap.
- **Volatile** (loses the data at power-off): register, cache, RAM. **Non-volatile:** SSD, HDD, tape.
- **SRAM vs DRAM:** SRAM = a few transistors per bit (a flip-flop), fast and expensive, no refresh, used for **cache**; DRAM = **one transistor + one capacitor** per bit, cheaper and denser but the charge leaks, so it must be **refreshed**.
- **Locality of reference:** programs reuse recent data (**temporal**) and nearby data (**spatial**), so a small fast cache serves most requests: average access time = hit time + miss rate × miss penalty.
- If one cache access (about 1 ns) is stretched to **1 second**, RAM would take about **100 s**, an SSD about **1.2 days**, an HDD seek about **116 days**.

### 8.4 Indexing: pros and cons

An **index** is a separate, **sorted (B-tree) or hashed copy of one or more columns** with pointers to the rows (like the index of a book).

```python
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
db.executemany("INSERT INTO users (name, age) VALUES (?, ?)", [(f"user{i}", 20 + i % 40) for i in range(1000)])

def plan(sql):
    return db.execute("EXPLAIN QUERY PLAN " + sql).fetchall()[0][-1]

print(plan("SELECT * FROM users WHERE name = 'user5'"))
db.execute("CREATE INDEX idx_name ON users(name)")
print(plan("SELECT * FROM users WHERE name = 'user5'"))
print(plan("SELECT * FROM users WHERE name LIKE '%5'"))
print(plan("SELECT * FROM users WHERE age + 1 = 30"))
db.execute("CREATE INDEX idx_age ON users(age)")
print(plan("SELECT * FROM users WHERE age BETWEEN 20 AND 25"))
```

Output:

```text
SCAN users
SEARCH users USING INDEX idx_name (name=?)
SCAN users
SCAN users
SEARCH users USING INDEX idx_age (age>? AND age<?)
```

| **Pros** | **Cons** |
| --- | --- |
| a search drops from $O(N)$ (scan every row) to $O(\log N)$ (B-tree) or about $O(1)$ (hash) | every `INSERT` / `UPDATE` / `DELETE` must also **update every index**: writes get slower |
| speeds up `WHERE`, `JOIN`, `ORDER BY`, ranges (`BETWEEN`) on a B-tree | takes **extra disk space and memory** |
| a unique index also enforces `UNIQUE` | **useless** for `LIKE '%x'`, for a column inside an expression (`age + 1 = 30`) and for columns with very few distinct values |
| | a **hash index** cannot do ranges or ordering; a compound index only helps when the **leftmost** columns are used |

Rule: index the columns you **search, join or sort by** often; **do not index everything**, and look at the query plan instead of assuming.

### 8.5 REST principles

REST is an **architectural style**, not a protocol; a **RESTful API** follows it over HTTP. Six constraints:

| Constraint | Meaning | In a Flask API |
| --- | --- | --- |
| **Client-server** | the client does the UI, the server the data and logic; they evolve separately | Vue / browser + Flask |
| **Stateless** | each request carries **everything** the server needs; the server keeps **no per-client session** | send the token (`Authorization: Bearer ...`) with every request |
| **Cacheable** | responses say whether they may be reused | `GET` responses with `Cache-Control` / `ETag` |
| **Layered system** | the client cannot tell whether it talks to the final server or to an intermediary | load balancer, proxy, API gateway |
| **Uniform interface** | resources have **URIs** (nouns), are handled with the **standard methods** (GET, POST, PUT, PATCH, DELETE), messages describe themselves (`Content-Type`, status code), responses may link to other resources | `/items`, `/items/5` and the verbs of section 6 |
| **Code on demand** (**optional**) | the server may send code that the client runs | JavaScript sent to the browser |

### 8.6 POUR: the four principles of accessibility

**POUR** (from the W3C **WCAG**, the Web Content Accessibility Guidelines) says content must be **P**erceivable, **O**perable, **U**nderstandable and **R**obust, so that people with visual, hearing, motor or cognitive disabilities (and everybody on a small screen or a bad connection) can use it. *This is not in the main notes; the table is the standard WCAG summary.*

| Principle | Question | What to do in HTML | A failure |
| --- | --- | --- | --- |
| **Perceivable** | can every user **sense** the content? | `alt` text on images; captions / transcripts for audio and video; enough **contrast**; do not use **colour alone** to carry meaning; text that can be resized | an error shown only by a red border |
| **Operable** | can every user **use** the controls? | everything works with the **keyboard** (a real `<button>` and `<a>`, visible focus, logical Tab order); enough time; no flashing content (more than 3 flashes per second); skip links; big enough targets | a menu that opens only on mouse hover; a `<div onclick>` that cannot be reached with Tab |
| **Understandable** | can every user **follow** it? | `<html lang="en">`, clear labels (`<label for>`), helpful **error messages**, consistent navigation, predictable behaviour | a form with no labels and "Error 17" |
| **Robust** | does it work with **many browsers and assistive technology**, now and later? | **valid, semantic HTML** (`header`, `nav`, `main`, `button`, `label`), ARIA only when HTML cannot say it | custom widgets built from `<div>`s that screen readers cannot name |

```html
<label for="n">Name</label> <input id="n">
<button id="real">Real button</button>
<div id="fake" onclick="void 0">Fake button</div>
```

In a real browser, clicking the **label** puts the cursor in the input (the label is linked by `for`), and pressing **Tab** reaches the `<button>` but **skips** the `<div>`: the keyboard user cannot operate it (Operable, Robust).

Output:

```text
click on label -> focus is on n
Tab -> focus moves to real
Tab again -> focus is not on fake
```

<details>
<summary>Test yourself (answers inside)</summary>

1. Scale up or scale out: a bank's balance database; a news site on election night? **Bank: scale up** (strong consistency, one machine); **election night: scale out** (traffic spike, availability).
2. Why can a CSR page be bad for a search crawler? The first HTML is nearly empty; the content appears only after JavaScript runs and calls the API.
3. Put in order of speed: SSD, tape, register, HDD, RAM, cache. **register, cache, RAM, SSD, HDD, tape.**
4. Name two costs of an index. **Slower writes; extra space.** (And it is not used for `LIKE '%x'`.)
5. Which REST constraint forbids storing the logged-in user in the server's memory? **Stateless.**
6. A video without captions: which POUR principle? **Perceivable.** A form that can only be sent with the mouse? **Operable.** A page with no `lang` and no labels? **Understandable.** Custom `<div>` buttons that a screen reader cannot name? **Robust.**

</details>

**Full notes:** [7-2 Scale up vs scale out](../week7/7-SQL-web.md#scale-up-vs-scale-out), [indexing](../week7/7-SQL-web.md#indexing), [7-3 Memory hierarchy](../week7/7-memory-architecture.md), [8-1 Frontend fundamentals (static, SSR, CSR)](../week8/8-frontend.md), [6-1 REST constraints](../week6/6-Rest-APIs.md#rest-constraints), [12 Scaling and service models](../week12/12-theory.md#scaling).

---

## 9. Numericals

**Recipe:** (1) write the **given** and the **asked** with units, (2) convert everything to **SI base units** (metres, seconds, **bits**), (3) apply the formula, (4) convert the answer to the unit that was asked. The papers say **1 KB = 1000 bytes, 1 MB = 1000 KB, 1 Gbps = 1000 Mbps**.

### 9.1 Unit conversion

| From → to | Rule | Example |
| --- | --- | --- |
| byte → bits | × 8 | 1 MB = 8 Mb |
| MB/s ↔ Mbps | × 8 / ÷ 8 | 750 Mbps = **93.75** MB/s |
| KB → MB → GB | ÷ 1000 each (course); **KiB, MiB, GiB** are ÷ 1024 | 2.5 GB = 2500 MB; 1536 KiB = **1.5** MiB |
| km/h → m/s | × 1000 / 3600 (= ÷ 3.6) | 90 km/h = **25** m/s |
| m/s → km/h | × 3.6 | 20 m/s = 72 km/h |
| s → ms → µs → ns | × 1000 each | 5 ms = 5000 µs |
| hours → seconds | × 3600 | 3 h = 10 800 s |
| $2^{10}, 2^{20}, 2^{30}$ | 1024, 1 048 576, 1 073 741 824 | |

```python
print(2.5 * 1000)                     # 2.5 GB in MB (decimal units of the course)
print(1536 / 1024)                    # 1536 KiB in MiB
print(750 / 8)                        # 750 Mbps in MB/s
print(90 * 1000 / 3600)               # 90 km/h in m/s
print(5 * 1000, 3 * 3600, 2 ** 20)
```

Output:

```text
2500.0
1.5
93.75
25.0
5000 10800 1048576
```

### 9.2 Data and bandwidth

| Quantity | Formula |
| --- | --- |
| time to send | $t = \dfrac{\text{size in bits}}{\text{bandwidth in bits/s}} = \dfrac{\text{bytes} \times 8}{\text{bps}}$ |
| bandwidth needed | $\text{requests/s} \times \text{size (bytes)} \times 8$ |
| users a link can serve | $\dfrac{\text{link bandwidth}}{\text{bandwidth per user}}$ |
| total time of one request | $\text{RTT} + \dfrac{\text{size}}{\text{bandwidth}}$ |
| data "in flight" (bandwidth-delay product) | $\text{bandwidth} \times \text{RTT}$ |

| Problem | Working | Answer |
| --- | --- | --- |
| Download 500 MB at 100 Mbps | $500 \times 8 = 4000$ Mb; $4000 \div 100$ | **40 s** |
| Download 1 GB at 8 Mbps | $8000 \div 8$ | **1000 s** (16.7 min) |
| **J26 Q5:** 6 Gbps server, 2 Mbps per client | $6000 \div 2$ | **3000** clients |
| **J25 Q11:** 2 Gbps, document size per second | $2000 \div 8$ | **250 MB** |
| 1000 students × 2 requests/s × 18.2 KB | $18.2 \times 1000 \times 2 \times 8 = 291\,200$ kbps | **291.2 Mbps** |
| 100 Mbps link, RTT 20 ms: data in flight | $100 \times 10^{6} \times 0.02 = 2 \times 10^{6}$ bits | **250 KB** |
| 10 Gbps link, 25 KB responses: responses/s | $\dfrac{10^{10}}{25\,000 \times 8}$ | **50 000** |
| 4 MB file, 32 Mbps, RTT 100 ms: total time | $0.1 + \dfrac{32}{32}$ | **1.1 s** |

### 9.3 Speed, distance, time

$t = \dfrac{d}{v}$. Signals travel at about $2 \times 10^{8}$ m/s in a cable and $3 \times 10^{8}$ m/s in air or vacuum. **RTT = 2 × one-way time.** Convert units **before** dividing.

| Problem | Working | Answer |
| --- | --- | --- |
| 2000 km of cable: one-way, RTT, requests/s | $\dfrac{2 \times 10^{6}}{2 \times 10^{8}} = 10$ ms; RTT 20 ms; $1 \div 0.02$ | **10 ms, 20 ms, 50** |
| **J26 Q12:** 12 500 km, RTT | $\dfrac{12.5 \times 10^{6}}{2 \times 10^{8}} = 62.5$ ms, × 2 | **125 ms** |
| A train at 180 km/h crosses 4.5 km | $\dfrac{4.5}{180}$ h $= 0.025$ h | **90 s** |
| 100 km/h for 15 min | $100 \times 0.25$ | **25 km** |
| Out at 60 km/h, back at 40 km/h: average speed | $\dfrac{2d}{d/60 + d/40}$ (**not** 50) | **48 km/h** |

### 9.4 Mixed problems

| Problem | Working | Answer |
| --- | --- | --- |
| **J25 Q12:** 3000 km; the request goes by cable, the response by air; 47 ms at the server | request $\dfrac{3 \times 10^{6}}{2 \times 10^{8}} = 15$ ms; $+ 47$; response $\dfrac{3 \times 10^{6}}{3 \times 10^{8}} = 10$ ms | **72 ms** |
| **M26 Q1:** train at 180 km/h leaves a tower of range 4.5 km (5 Mbps), starting next to it: data used | time $= 90$ s; $5 \times 90 = 450$ Mb; $\div 8$ | **56.25 MB** |
| A car at 72 km/h drives through the centre of a hotspot of radius 1 km (20 Mbps): data | path $2$ km; $\dfrac{2}{72}$ h $= 100$ s; $20 \times 100 = 2000$ Mb | **250 MB** |
| Video at 4 Mbps for 2 hours: file size | $4 \times 7200 = 28\,800$ Mb; $\div 8$ | **3600 MB = 3.6 GB** |
| 3 requests, one after the other, to a server 3000 km away (cable); each answer is 50 KB over 10 Mbps | RTT $= 30$ ms; transfer $\dfrac{50\,000 \times 8}{10^{7}} = 40$ ms; $(30 + 40) \times 3$ | **210 ms** |

### 9.5 Optimal bit representation

To give **N different things** a code of the **same length**, you need $\lceil \log_2 N \rceil$ bits ($k$ bits make $2^k$ codes). To count from $0$ to $M$ you need $\lceil \log_2 (M + 1) \rceil$ bits.

| To store | N | bits |
| --- | --- | --- |
| lowercase letters, or letters + space | 26, 27 | **5** (16 < 26 ≤ 32) |
| upper + lower case letters; letters + digits | 52, 62 | **6** |
| ASCII | 128 | **7** |
| a decimal digit | 10 | **4** |
| month; day of month; hour; minute | 12; 31; 24; 60 | **4; 5; 5; 6** |
| 1000 user ids | 1000 | **10** ($2^{10} = 1024$) |
| counting 0..100, 0..255, **0..256**, 0..1000 | 101, 256, **257**, 1001 | **7, 8, 9, 10** |

```python
import math
print({n: math.ceil(math.log2(n)) for n in [26, 27, 52, 62, 128, 10, 12, 31, 24, 60, 1000]})
print([math.ceil(math.log2(m + 1)) for m in (100, 255, 256, 1000)])
```

Output:

```text
{26: 5, 27: 5, 52: 6, 62: 6, 128: 7, 10: 4, 12: 4, 31: 5, 24: 5, 60: 6, 1000: 10}
[7, 8, 9, 10]
```

- **J26 Q13:** a document with only lowercase letters (all 26 occur), every letter with the same code length: **5 bits**.
- 1000 lowercase letters at 5 bits = 5000 bits = **625 bytes**, against 1000 bytes in 8-bit ASCII (a saving of 37.5 %).
- **Variable length** codes (Huffman) give **frequent** symbols **shorter** codes: for `a` 50 %, `b` 25 %, `c` 25 % the codes `0`, `10`, `11` average $0.5 \times 1 + 0.25 \times 2 + 0.25 \times 2 = 1.5$ bits, against 2 bits for a fixed code.
- 24-bit RGB colour: $2^{24} = 16\,777\,216$ colours (8 bits per channel).

### 9.6 Number system conversion

| Method | How |
| --- | --- |
| any base → decimal | digit × base$^{\text{position}}$ (position 0 on the right), add |
| decimal → base $b$ | divide by $b$ repeatedly; read the **remainders from the bottom to the top** |
| binary ↔ octal / hex | group bits in **3 / 4 from the right**; convert each group |
| decimal fraction → binary | multiply by 2; the integer parts read **top to bottom** |

| Problem | Working | Answer |
| --- | --- | --- |
| $110101_2 \to$ decimal | $32 + 16 + 4 + 1$ | $53$ |
| $45_{10} \to$ binary | $45 \div 2 \dots$ remainders upwards | $101101_2$ |
| $254_{10} \to$ hex | $15 \cdot 16 + 14$ | $FE_{16}$ |
| $11101101_2 \to$ hex | $1110\;1101$ | $ED_{16}$ |
| $10111101_2 \to$ octal | $010\;111\;101$ | $275_8$ |
| $624_8 \to$ decimal | $6 \cdot 64 + 2 \cdot 8 + 4$ | $404$ |
| $9B_{16} \to$ decimal | $9 \cdot 16 + 11$ | $155$ |
| $0.625_{10} \to$ binary | $\times 2$: 1.25 → 1, 0.5 → 0, 1.0 → 1 | $0.101_2$ |

```python
print(bin(45), oct(254), hex(254), int("101101", 2), int("FE", 16), int("624", 8), int("9B", 16))
print(format(0b10111101, "o"), format(0xED, "08b"), format(5, "04b"))
print(sum(int(b) * 2 ** i for i, b in enumerate(reversed("110101"))))
```

Output:

```text
0b101101 0o376 0xfe 45 254 404 155
275 11101101 0101
53
```

**M26 Q10 (MSQ)** from the same topic: UTF-8 is variable length and can represent all of Unicode (**A**), HTML attribute names are case-insensitive (**B**), UTF-32 is fixed length with 4 bytes per character (**D**); inline CSS for large projects is **not** preferred (C false).

### 9.7 IP address representations

An **IPv4** address is **32 bits** = 4 bytes, written as four decimal numbers (0-255) separated by dots. The same address can be written in **binary, hex or as one 32-bit integer**. **IPv6** has **128 bits**: 8 groups of 4 hex digits separated by colons.

```python
import ipaddress
ip = ipaddress.ip_address("192.168.1.10")
print(int(ip), format(int(ip), "032b"), hex(int(ip)))
print(".".join(format(int(p), "08b") for p in "172.16.10.25".split(".")))
print(".".join(format(int(p), "02X") for p in "172.16.10.25".split(".")))
print(ipaddress.ip_address(3232235786))
net = ipaddress.ip_network("192.168.1.0/24")
print(net.netmask, net.num_addresses, net.num_addresses - 2, net.broadcast_address)
print(ipaddress.ip_address("2001:0db8:0000:0000:0000:ff00:0042:8329").compressed)
print(ipaddress.ip_address("::1").exploded)
print(int(ipaddress.ip_address("::ffff:172.16.10.25")) == int(ipaddress.ip_address("::ffff:ac10:0a19")))
print(ipaddress.ip_address("10.0.0.1").is_private, ipaddress.ip_address("8.8.8.8").is_private)
```

Output:

```text
3232235786 11000000101010000000000100001010 0xc0a8010a
10101100.00010000.00001010.00011001
AC.10.0A.19
192.168.1.10
255.255.255.0 256 254 192.168.1.255
2001:db8::ff00:42:8329
0000:0000:0000:0000:0000:0000:0000:0001
True
True False
```

- **Dotted decimal → binary:** each number is one byte (8 bits); `172` = `10101100`. **→ integer:** $a \cdot 2^{24} + b \cdot 2^{16} + c \cdot 2^{8} + d$.
- **A `/n` network** keeps the first $n$ bits fixed: $2^{32-n}$ addresses, **two fewer usable hosts** (network and broadcast address): `/24` has 256 addresses and 254 hosts, `/26` has 64 and 62.
- **IPv6 shortening:** drop the **leading zeros** of each group, then replace the **longest run of all-zero groups** by `::` (only **once**): `2001:0db8:0000:0000:0000:ff00:0042:8329` → `2001:db8::ff00:42:8329`. `::1` is the loopback address (IPv4 `127.0.0.1`). An IPv4 address inside IPv6 is written `::ffff:172.16.10.25` = `::ffff:ac10:0a19`.
- Private IPv4 ranges: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`; `127.0.0.1` is **loopback**; `0.0.0.0` as a server address means **all interfaces**.
- The notes' MCQ: `172.16.10.25` in the 4-group format of the question is `0000:0000:AC10:0A19` (a real IPv6 address has eight groups).

<details>
<summary>Mixed practice (answers inside)</summary>

1. A 4 MB file over 32 Mbps with an RTT of 100 ms: total time? **1.1 s** ($4 \times 8 = 32$ Mb, 1 s, plus 0.1 s).
2. Bits to give 200 different symbols the same code length? **8** ($2^7 = 128 < 200 \le 256$).
3. `0xFF.0x80.0x00.0x01` in dotted decimal? **255.128.0.1**.
4. A `/26` network: addresses and usable hosts? **64 and 62**.
5. A server link of 10 Gbps, each response 25 KB: responses per second? **50 000**.
6. A signal travels 6000 km in a cable and comes back: RTT? $\dfrac{6 \times 10^{6}}{2 \times 10^{8}} = 30$ ms one way, **60 ms**.

</details>

**Full notes:** [1-2 Latency and bandwidth](../week1/1-2-latency-bandwidth.md), [0-metrics (units)](../week0/0-metrics.md), [2-2 Number systems](../week2/2-2-number-systems.md), [1-3 IP address](../week1/1-3-network-history-TCP.md#ip-address), [7-3 Memory bandwidth and cache numbers](../week7/7-memory-architecture.md#estimating-the-memory-bandwidth).

---

## Appendix A: Vue, Vue Router and Vuex PYQs

These are **not on your list**, but they are about **half of the marks** of the three MAD II papers, so the rules and the answers are here. Every row was **run** (Vue 2.7, Vue Router 3, Vuex 3 in Chromium). The code of each question is in the paper; only the rule is repeated here.

**Rules**

| Topic | Rule |
| --- | --- |
| **Lifecycle (Vue 2)** | `beforeCreate` (no data yet: `this.message` is `undefined`) → `created` (data exists, DOM not yet) → `beforeMount` → `mounted` (DOM exists) → `beforeUpdate` / `updated` → `beforeDestroy` (still fully usable: **clean up timers here**) → `destroyed`. Load initial data in `created`, start DOM-related work in `mounted`. |
| **Directives** | `v-if` **adds / removes** the element (nothing in the DOM when false); `v-show` keeps it and only sets `display: none`; they can be used together. `:disabled="loading"` disables a button while a request runs. |
| **Computed vs watch** | `computed` is a **cached value derived** from other data and is available from the start; `watch` **runs a function when something changes** (not on first load unless `immediate: true`). |
| **Child to parent** | the child calls `this.$emit("name", payload)`; the parent listens with `@name="handler"` on the child's tag (the handler receives the payload). |
| **Slots** | `<slot>` (default) and `<slot name="x">` in the component; `<template #x>` in the parent fills it. A `<template>` whose name has **no matching slot is dropped**; loose content outside any `<template #...>` goes to the **default slot** (but if there is also an explicit `<template #default>`, Vue 2.7 **ignores** the loose content); a slot with **no content renders nothing**. |
| **Vue Router 3** | `routes: [{ path, component }]`; `<router-view>` shows the matched component; `<router-link to>`. **Nested** routes: `children` (the parent needs its own `<router-view>`; a **child path has no leading `/`**). `path: "*"` catches everything unmatched (put it **last**). `:param` → `this.$route.params.param` (**`$route`** is the current route, **`$router`** is the navigator: `push`, `go(-1)`). `this.$router.push({ name: "Settings" })` uses the **route name**. `mode: "history"` gives clean URLs (needs a server that returns `index.html` for every path); the default **hash** mode keeps the route after `#`. |
| **Vuex** | **state** (the data) → read through **getters** (computed for the store) → changed **only by mutations**, which must be **synchronous**: `store.commit("name", payload)`. **Actions** may be asynchronous and call `commit`: `store.dispatch("name", payload)` (returns a Promise). Components read with `this.$store.state.x` (in `computed`). Changing state directly (`this.$store.state.cart.push(...)`) works in non-strict mode but **leaves no mutation record** in the devtools. |

**Answers**

| PYQ | Answer | Why (checked by running) |
| --- | --- | --- |
| **A25 Q7** | **C** `DashboardStats Component` | `/dashboard/stats` matches the child `stats` inside `Dashboard`: both components render |
| **A25 Q13** | **D** both 404 | `/dashboard/unknown` has no child `unknown`, and `/dashboards/stats` does not exist: both fall to `path: "*"` |
| **A25 Q8** | **B** `Created Hook`, `Mounted Hook`, `Data updated after fetch`; page `Data Loaded` | `created` and `mounted` run first; the `await` finishes after 1 s |
| **A25 Q10** | **B** `Ready-Prep-Live`, counter `2`, items `3` | in `beforeCreate` the data does not exist yet, so its changes are lost; then counter $0 + 3 - 2 = 1$, $\times 2 = 2$; items B, C, D |
| **A25 Q11** (MSQ) | the paper's key: **A, C, D** | A (`this.$store.state.score`), **B** (`this.$store.commit('increaseScore')`) and D (`dispatch('increaseScoreAsync')`) all work when run. **C `this.increaseScore()` throws `TypeError`** (the component has no such method; it would need `mapMutations`) and E (`this.$store.increaseScoreAsync()`) throws too. The printed key marks C and leaves B unmarked, which looks like an error in the key: write what runs (A, B, D) and know the key differs |
| **A25 Q12** (MSQ) | **A, C, E** | history mode: `/inventory/101` renders Canvas; `/inventory` and `/products/101` hit `*`; `/#/inventory/102` is the path `/`, so it also hits `*` (B false); `/inventory/103` has no item and the template fails (D false) |
| **A25 Q14** | **B** (the paper's key) | `sidebar`, `actions` and the default slot (`h3`, `p`) are rendered; `#footer` has no slot of that name (the component's slot is `summary`), so **"Last updated: Today" never appears** (A and D wrong). B is the closest and is the key, but note: when a `<template #default>` exists, Vue 2.7.16 **ignores** the loose `<div>Extra content outside templates</div>` (run: it is not rendered); the key's B shows it. Exam answer: **B** |
| **A25 Q15** | **B** (1, then 2) | `dispatch` runs the action body synchronously: Alice becomes inactive at once (count 2 → 1); David is added after 100 ms (count 2) |
| **A25 Q16** | **B** | `loading` is true for 1 s: `Loading data...` shows (`v-if`), the message is hidden by `v-show`; then the message replaces it |
| **A25 Q17** | **C** | the button gets `:disabled="loading"`; a quick second click is then ignored: one request instead of two |
| **Ap26 Q2** | **C** (`1`) | the action body is synchronous up to its end: the todo is already in the state when `console.log(length)` runs; `done` is printed later |
| **Ap26 Q3** | **B** | `displayedProducts` is only filled by the **watcher**, which does not run on the first load: the first view is empty until the route parameter changes (`computed` would work immediately) |
| **Ap26 Q6** | **A** (3) | Bob becomes active: the getters are recomputed, three active users |
| **Ap26 Q7** | **B** | `beforeDestroy` runs just before teardown, `destroyed` after it |
| **Ap26 Q13** | **C** `Rewa` | `/#/b`: the first district whose waterfall starts with `B` is `Bahuti Falls`, in Rewa |
| **Ap26 Q15** | **A, B** | `@message="updateMessage('Hello')"` with `$emit("message")` and `@message="updateMessage"` with `$emit("message", "Hello")` both set the message; `this.emit` and `@updateMessage="message"` do not |
| **Ap26 Q16** | **A, B, C** | `v-if` false: no element; `v-show` false: element present but hidden; after the toggle both are visible |
| **Ap26 Q5, Q9** | see section 8.2 and the JavaScript table | REST theory; permalink |
| **Au26 Q7** | **A** | a mutation must be **synchronous** (no timers, no `fetch`, no `Promise`) so the devtools can record each state change |
| **Au26 Q10** | **A, B, C** | `created()` loads data, `mounted()` starts a timer, `beforeDestroy()` clears it; `data` is declared in the component options, not in `destroyed` |
| **Au26 Q11** | **A, B, C** | `children` nests routes, `*` is the fallback, `$router.go(-1)` goes back one entry; the router does not remove components |
| **Au26 Q12** | **B** | a mutation receives `state`: `state.products.forEach(...)`; `this.$store`, `commit` and `dispatch` are not available there |
| **Au26 Q13** | **B** | `addItem_A` commits at once, `addItem_B` dispatches the action which commits **after 500 ms**; `addItem_C` changes the state directly: it works (no error in non-strict mode) but is **not** in the mutation history |
| **Au26 Q14** | **C** `A: undefined`, `B: ""`, `C: Hello from Vue!` | no data in `beforeCreate`, an empty string in `created` (the new value is set after the log), the updated DOM in `mounted` |
| **Au26 Q15** | **B** | `this.$route.params.username` (`$route` is the current route; `query` would read `?username=`) |
| **Au26 Q16** | **C** | `this.$router.push({ name: "Settings" })` goes to `/settings` |
| **Ap26 Q14** | see the JavaScript table | token in `localStorage`, validated by a promise |

<details>
<summary>The rows that were not run</summary>

**Ap26 Q12** (the URL is hidden behind the code in the PDF), **A25 Q3 / Q5** and the concept questions (Au26 Q9, Au26 Q7's "why") are answered from the rules above; they have no output to run.

</details>
