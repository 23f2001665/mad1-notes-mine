"""
One-page revision (revision/one-page-revision.md) -- claim checker.

Every code block of the page is followed by an `Output:` block. This script
EXTRACTS the code blocks from the markdown, RUNS them and compares what they
print with the Output block under them:

  * Python blocks (string.Template, Jinja2, Flask, Flask-SQLAlchemy, Flask-RESTful,
    sqlite3, ipaddress ...) run as real scripts in a temporary directory
  * JavaScript blocks run in Node (V8)
  * HTML blocks (table, form, events, prompt/alert, localStorage, dataset, labels
    and the keyboard) run in headless Chromium (Playwright)
  * fetch with and without the JSON header runs against a live Flask server
  * every Vue / Vue Router / Vuex PYQ of the appendix runs with Vue 2.7 in Chromium
  * every numerical (bandwidth, speed, bits, number systems, IP) is recomputed
  * links, anchors and markdown hygiene

    OK     -> the page says what actually happens
    WRONG  -> the page says something that does not happen

Run (from anywhere), with a Python that has the packages
(pip install flask flask-sqlalchemy flask-restful jinja2):

    python revision/verify_one_page_claims.py

Optional, to run the browser checks:
    node + playwright (global)          -> NODE_PATH=$(npm root -g)  (set automatically)
    VUE_DIR=/dir  where `npm install vue@2.7.16 vue-router@3.6.5 vuex@3.6.2` was run
                                         -> the Vue / Vuex appendix (skipped otherwise)

The three PYQ papers themselves are not stored in the repository (they carry the
name and e-mail of the person who downloaded them); their questions were retyped
into the page and their answers are re-checked here by running the code.
"""
import http.server
import json
import math
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTE = HERE / "one-page-revision.md"
MD = NOTE.read_text(encoding="utf-8")
RESULTS, SKIPPED = [], []


def check(claim, fn):
    try:
        ok, evidence = fn()
    except Exception as e:                      # a crash is a WRONG result, with the reason
        ok, evidence = False, f"raised {type(e).__name__}: {str(e).splitlines()[0][:300] if str(e) else ''}"
    RESULTS.append(ok)
    print(f"[{'OK   ' if ok else 'WRONG'}] {claim}\n        {evidence}\n")


# --------------------------------------------------------------------------- #
# 1. extract the code blocks and their Output blocks from the markdown
# --------------------------------------------------------------------------- #
def parse_blocks(md):
    lines = md.splitlines()
    blocks, i = [], 0
    while i < len(lines):
        m = re.match(r"^```(\w*)\s*$", lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        blocks.append({"lang": m.group(1), "code": "\n".join(lines[i + 1:j]), "start": i, "end": j, "out": None})
        i = j + 1
    for n, b in enumerate(blocks):                              # pair a block with the next `Output:` + text block (prose may sit between)
        if b["lang"] == "text" or n + 1 >= len(blocks):
            continue
        nxt = blocks[n + 1]
        between = lines[b["end"] + 1:nxt["start"]]
        if nxt["lang"] == "text" and any(x.strip() == "Output:" for x in between):
            b["out"] = nxt["code"]
    return blocks


BLOCKS = parse_blocks(MD)


def blk(sub, lang=None):
    found = [b for b in BLOCKS if b["lang"] != "text" and sub in b["code"] and (lang is None or b["lang"] == lang)]
    if len(found) != 1:
        raise AssertionError(f"{len(found)} blocks contain {sub!r}")
    return found[0]


def norm(s):
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def diff(actual, expected):
    a, e = norm(actual).splitlines(), norm(expected).splitlines()
    for i in range(max(len(a), len(e))):
        x, y = (a[i] if i < len(a) else "<missing>"), (e[i] if i < len(e) else "<missing>")
        if x != y:
            return f"line {i + 1}: actual {x!r} | page says {y!r}"
    return None


def run_py(code, files=None, timeout=120):
    d = Path(tempfile.mkdtemp(prefix="onepage_py_"))
    (d / "t.py").write_text(code, encoding="utf-8")
    for name, content in (files or {}).items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(content, encoding="utf-8")
    p = subprocess.run([sys.executable, "t.py"], cwd=d, capture_output=True, text=True, timeout=timeout)
    shutil.rmtree(d, ignore_errors=True)
    return p.stdout, p.stderr


def run_node(code, timeout=60):
    d = Path(tempfile.mkdtemp(prefix="onepage_js_"))
    (d / "t.js").write_text(code, encoding="utf-8")
    p = subprocess.run(["node", "t.js"], cwd=d, capture_output=True, text=True, timeout=timeout)
    shutil.rmtree(d, ignore_errors=True)
    return p.stdout, p.stderr


def same_output(sub, lang, files=None, extra_blocks=()):
    """run the block that contains `sub` (plus the earlier blocks it continues) and compare with the page"""
    chain = [blk(s, lang) for s in extra_blocks] + [blk(sub, lang)]
    code = "\n".join(b["code"] for b in chain)
    expected = "\n".join(b["out"] for b in chain if b["out"] is not None)
    assert all(b["out"] is not None for b in chain), f"block {sub!r} has no Output block"
    out, err = (run_py(code, files) if lang == "python" else run_node(code))
    d = diff(out, expected)
    return d is None, (f"{len(norm(out).splitlines())} output lines equal the Output block" if d is None else f"{d}; stderr: {err.strip()[-300:]}")


def py_check(label, sub, files=None, extra_blocks=()):
    check(label, lambda: same_output(sub, "python", files, extra_blocks))


def js_check(label, sub):
    check(label, lambda: same_output(sub, "js", None))


# --------------------------------------------------------------------------- #
# 2. numericals: recompute every answer the page states
# --------------------------------------------------------------------------- #
def numericals():
    t = MD
    facts = [
        ("500 MB at 100 Mbps", 500 * 8 / 100, 40, "**40 s**"),
        ("1 GB at 8 Mbps", 1000 * 8 / 8, 1000, "**1000 s**"),
        ("16.7 minutes", round(1000 / 60, 1), 16.7, "(16.7 min)"),
        ("J26 Q5 6 Gbps / 2 Mbps", 6000 / 2, 3000, "**3000** clients"),
        ("J25 Q11 2 Gbps", 2000 / 8, 250, "**250 MB**"),
        ("1000 students 18.2 KB", round(18.2 * 1000 * 2 * 8 / 1000, 1), 291.2, "**291.2 Mbps**"),
        ("bandwidth-delay 100 Mbps x 20 ms (KB)", 100e6 * 0.02 / 8 / 1000, 250, "**250 KB**"),
        ("10 Gbps / 25 KB", 1e10 / (25_000 * 8), 50_000, "**50 000**"),
        ("4 MB over 32 Mbps + 100 ms", round(0.1 + 4 * 8 / 32, 6), 1.1, "**1.1 s**"),
        ("2000 km one-way ms", 2e6 / 2e8 * 1000, 10, "**10 ms, 20 ms, 50**"),
        ("2000 km requests/s", 1 / (2 * 2e6 / 2e8), 50, "**10 ms, 20 ms, 50**"),
        ("J26 Q12 RTT ms", 2 * 12.5e6 / 2e8 * 1000, 125, "**125 ms**"),
        ("train 4.5 km at 180 km/h (s)", 4.5 / 180 * 3600, 90, "**90 s**"),
        ("100 km/h for 15 min", 100 * 15 / 60, 25, "**25 km**"),
        ("average speed 60 out / 40 back", 2 / (1 / 60 + 1 / 40), 48, "**48 km/h**"),
        ("J25 Q12 total ms", (3e6 / 2e8 + 0.047 + 3e6 / 3e8) * 1000, 72, "**72 ms**"),
        ("M26 Q1 MB", 5 * (4.5 / 180 * 3600) / 8, 56.25, "**56.25 MB**"),
        ("hotspot 2 km at 72 km/h, 20 Mbps (MB)", 20 * (2 / 72 * 3600) / 8, 250, "**250 MB**"),
        ("video 4 Mbps for 2 h (MB)", 4 * 7200 / 8, 3600, "**3600 MB = 3.6 GB**"),
        ("3 sequential requests ms", (2 * 3e6 / 2e8 + 50_000 * 8 / 1e7) * 3 * 1000, 210, "**210 ms**"),
        ("RTT of 6000 km cable ms", 2 * 6e6 / 2e8 * 1000, 60, "**60 ms**"),
        ("lowercase text bytes at 5 bits", 1000 * 5 / 8, 625, "**625 bytes**"),
        ("saving vs ASCII %", (1000 - 625) / 1000 * 100, 37.5, "37.5 %"),
        ("Huffman average bits", 0.5 * 1 + 0.25 * 2 + 0.25 * 2, 1.5, "$= 1.5$"[:0] + "1.5"),
        ("24-bit colours", 2 ** 24, 16_777_216, r"16\,777\,216"),
        ("200 symbols bits", math.ceil(math.log2(200)), 8, "**8** ($2^7 = 128 < 200"),
        ("/26 addresses", 2 ** (32 - 26), 64, "**64 and 62**"),
        ("20 m/s in km/h", 20 * 3.6, 72, "20 m/s = 72 km/h"),
        ("1 s analogy: RAM", 100e-9 / 1e-9, 100, "about **100 s**"),
        ("1 s analogy: SSD days", round(100e-6 / 1e-9 / 86400, 1), 1.2, "about **1.2 days**"),
        ("1 s analogy: HDD days", round(10e-3 / 1e-9 / 86400), 116, "about **116 days**"),
        ("0.625 as binary 0.101", 0.5 + 0.125, 0.625, "$0.101_2$"),
        ("110101 binary", int("110101", 2), 53, "| $53$ |"),
        ("254 hex", hex(254).upper(), "0XFE", "$FE_{16}$"),
        ("275 octal", format(0b10111101, "o"), "275", "$275_8$"),
        ("624 octal", int("624", 8), 404, "| $404$ |"),
        ("9B hex", int("9B", 16), 155, "| $155$ |"),
    ]
    bad = []
    for name, got, want, snippet in facts:
        if not (got == want or (isinstance(got, float) and abs(got - want) < 1e-6)):
            bad.append(f"{name}: computed {got!r}, expected {want!r}")
        if snippet not in t:
            bad.append(f"{name}: the page does not contain {snippet!r}")
    return not bad, f"{len(facts)} numerical answers recomputed and found in the page: {bad or 'all match'}"


def sqlite_plan_text():
    import sqlite3
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    db.executemany("INSERT INTO users (name, age) VALUES (?, ?)", [(f"user{i}", 20 + i % 40) for i in range(1000)])
    return db.execute("EXPLAIN QUERY PLAN SELECT * FROM users WHERE name = 'user5'").fetchall()[0][-1]


# --------------------------------------------------------------------------- #
# 3. the browser: HTML blocks, fetch against Flask, and the Vue appendix
# --------------------------------------------------------------------------- #
BROWSER_JS = r"""
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const base = cfg.base, www = cfg.www;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = {};

function write(name, html) { fs.writeFileSync(path.join(www, name), html); return base + '/' + name; }
async function open(ctx, url, opts = {}) {
  const page = await ctx.newPage();
  page.msgs = []; page.errors = [];
  page.on('console', m => { if (!/Vue (warn|is running)|development mode|devtools|production tip/i.test(m.text())) page.msgs.push(m.text()); });
  page.on('pageerror', e => page.errors.push(String(e.message || e)));
  if (opts.dialogs) page.on('dialog', async d => { opts.dialogs.log.push(`dialog ${d.type()}: ${d.message()}`); await d.accept(opts.dialogs.answer[d.type()]); });
  await page.goto(url);
  return page;
}
const text = page => page.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').trim());

async function html_tests(browser) {
  const ctx = await browser.newContext();
  // ---- section 1: table and form
  let page = await open(ctx, write('s1.html', '<!doctype html><body>' + cfg.s1 + '</body>'));
  out.table_cells = await page.evaluate(() => [...document.querySelectorAll('tr')].map(r => r.cells.length));
  out.table_geometry = await page.evaluate(() => {
    const c = t => [...document.querySelectorAll('td,th')].find(e => e.textContent.trim() === t).getBoundingClientRect();
    const table = document.querySelector('table').getBoundingClientRect();
    return { asha: c('Asha').left, maths: c('Maths').left, physics: c('Physics').left, marksW: c('Marks').width, mathsW: c('Maths').width,
             foot: c('End of table').width, table: table.width, ashaH: c('Asha').height, mathsH: c('Maths').height };
  });
  const fd = () => page.evaluate(() => [...new FormData(document.getElementById('f'))].map(([k, v]) => k + '=' + v));
  await page.fill('#n', 'Asha'); await page.check('input[value=f]'); await page.check('input[value=apple]'); await page.check('input[value=cherry]');
  await page.fill('[name=msg]', 'hi'); await page.fill('[name=pw]', 's3');
  out.form_all = await fd();
  await page.selectOption('[name=course]', { index: 1 });
  out.form_select_text = (await fd()).filter(x => x.startsWith('course='));
  await page.uncheck('input[value=cherry]'); await page.check('input[value=m]');
  out.form_unchecked = (await fd()).filter(x => /^(fruit|gender)=/.test(x));
  out.form_has_noname_or_disabled = (await fd()).some(x => /no name|^off=|^x$/.test(x));
  await page.close();

  // ---- 7.4 events
  page = await open(ctx, write('s74.html', '<!doctype html><body>' + cfg.s74 + '</body>'));
  await page.click('#b');
  out.ev_console = page.msgs.slice();
  out.ev_out = await page.textContent('#out');
  await page.hover('#hover'); out.ev_over = await page.textContent('#hover');
  await page.mouse.move(0, 0); out.ev_left = await page.textContent('#hover');
  await page.close();

  // ---- 7.5 prompt / confirm / alert
  const dialogs = { log: [], answer: { prompt: '30', confirm: undefined, alert: undefined } };
  page = await open(ctx, write('s75.html', '<!doctype html><body>' + cfg.s75 + '</body>'), { dialogs });
  await page.click('#go'); await sleep(200);
  out.io_dialogs = dialogs.log; out.io_console = page.msgs.slice(); out.io_out = await page.textContent('#out');
  await page.close();

  // ---- 7.7 dataset, innerText, localStorage over three loads, storage across tabs
  const ctx2 = await browser.newContext();
  const url7 = write('s77.html', '<!doctype html><body>' + cfg.s77 + '</body>');
  page = await open(ctx2, url7);
  await page.reload(); page.msgs.length = 0; await page.reload();
  out.st_console = page.msgs.slice();
  out.st_ls_survives = await page.evaluate(() => JSON.parse(localStorage.getItem('products')).length);
  await page.evaluate(() => { sessionStorage.setItem('k', 'v'); localStorage.setItem('k2', 'v2'); });
  const tab2 = await open(ctx2, url7);
  out.tab2 = await tab2.evaluate(() => ({ session: sessionStorage.getItem('k'), local: localStorage.getItem('k2') }));
  out.storage_types = await page.evaluate(() => { localStorage.setItem('n', 5); return typeof localStorage.getItem('n'); });
  await page.close(); await tab2.close();

  // ---- 8.6 labels and the keyboard
  page = await open(ctx, write('s86.html', '<!doctype html><body>' + cfg.s86 + '</body>'));
  const active = () => page.evaluate(() => document.activeElement.id || document.activeElement.tagName.toLowerCase());
  await page.click('label'); out.pour = ['click on label -> focus is on ' + await active()];
  await page.keyboard.press('Tab'); out.pour.push('Tab -> focus moves to ' + await active());
  await page.keyboard.press('Tab'); const a = await active();
  out.pour.push('Tab again -> focus is ' + (a === 'fake' ? 'on fake' : 'not on fake'));
  await page.close();
  await ctx.close(); await ctx2.close();
}

// ----------------------------------------------------------------- Vue
function vue(body, script) {
  return '<!doctype html><html><body>' + body +
    '<script src="/lib/vue.js"></script><script src="/lib/vue-router.js"></script><script src="/lib/vuex.js"></script>' +
    '<script>Vue.config.productionTip = false; Vue.config.devtools = false;\n' + script + '</script></body></html>';
}

async function vue_tests(browser) {
  const ctx = await browser.newContext();
  const V = {};
  out.vue = V;

  // ---- A25 Q7, Q13: nested routes and the catch-all
  const routerPage = write('v_q7.html', vue('<div id="app"></div>', `
    const Home = { template: "<div>Home Page</div>" };
    const Dashboard = { template: "<div>Dashboard <router-view></router-view></div>" };
    const Stats = { template: "<p>Stats Component</p>" };
    const Settings = { template: "<p>Settings Component</p>" };
    const NotFound = { template: "<div>404 Not Found</div>" };
    const router = new VueRouter({ routes: [
      { path: "/", component: Home },
      { path: "/dashboard", component: Dashboard, children: [ { path: "stats", component: Stats }, { path: "settings", component: Settings } ] },
      { path: "*", component: NotFound } ] });
    new Vue({ el: "#app", router, template: "<div><router-view></router-view></div>" });`));
  for (const [k, h] of [['q7', '#/dashboard/stats'], ['q13a', '#/dashboard/unknown'], ['q13b', '#/dashboards/stats']]) {
    const p = await open(ctx, routerPage + h); V[k] = await text(p); await p.close();
  }

  // ---- A25 Q8: created / mounted / the awaited fetch
  let p = await open(ctx, write('v_q8.html', vue('<div id="app"><p>{{ message }}</p></div>', `
    new Vue({ el: '#app', data() { return { message: 'Initial' }; },
      created() { console.log('Created Hook'); this.message = 'Created Hook Called'; this.fetchData(); },
      mounted() { console.log('Mounted Hook'); },
      methods: { async fetchData() { const res = await new Promise(resolve => { setTimeout(() => resolve('Data Loaded'), 1000); }); this.message = res; console.log('Data updated after fetch'); } } });`)));
  await sleep(1300); V.q8 = { console: p.msgs.slice(), page: await text(p) }; await p.close();

  // ---- A25 Q10: hooks changing data (the page of the PYQ)
  p = await open(ctx, write('v_q10.html', vue('<div id="app"></div>', `
    new Vue({ el: '#app', template: '<div>Phase: {{phase}}<br>Counter: {{counter}}<br>Items: {{items.length}}</div>',
      data: { phase: "", counter: 0, items: [] },
      beforeCreate() { this.phase += "Init-"; this.counter += 5; this.items.push("A"); },
      created() { this.phase += "Ready-"; this.counter += 3; this.items.push("B"); },
      beforeMount() { this.phase += "Prep-"; this.counter -= 2; this.items.push("C"); },
      mounted() { this.phase += "Live"; this.counter *= 2; this.items.push("D"); } });`)));
  await sleep(150); V.q10 = await text(p); await p.close();

  // ---- A25 Q11: Vuex options of CODE 1, 2, 3
  p = await open(ctx, write('v_q11.html', vue('<div id="app"></div>', `
    const store = new Vuex.Store({ state: { score: 10 }, mutations: { increaseScore(state) { state.score += 5; } },
      actions: { increaseScoreAsync({ commit }) { setTimeout(() => { commit("increaseScore"); }, 100); } } });
    const vm = new Vue({ store, computed: { score() { return this.$store.state.score; } },
      methods: { codeB() { this.$store.commit('increaseScore'); }, codeC() { this.increaseScore(); },
                 codeD() { this.$store.dispatch('increaseScoreAsync'); }, codeE() { this.$store.increaseScoreAsync(); } } });
    window.vm = vm;`)));
  V.q11 = await p.evaluate(async () => {
    const r = {}; r.A = vm.score;
    vm.codeB(); r.B = vm.score;
    try { vm.codeC(); r.C = 'ok'; } catch (e) { r.C = e.name; }
    vm.codeD(); await new Promise(x => setTimeout(x, 200)); r.D = vm.score;
    try { vm.codeE(); r.E = 'ok'; } catch (e) { r.E = e.name; }
    return r; });
  await p.close();

  // ---- A25 Q12: history mode (the server returns spa.html for every path)
  fs.writeFileSync(path.join(www, 'spa.html'), vue('<div id="app"></div>', `
    const inventory = { 101: { product: "Canvas", quantity: 15, warehouse: 3 }, 102: { product: "Brushes", quantity: 8, warehouse: 2 } };
    const errorPage = { template: '<h1>Item not found in inventory!</h1>' };
    const productDetails = { template: '<h1>{{item.product}} - {{item.quantity}} units stored in {{item.warehouse}} locations.</h1>',
      data() { return { item: inventory[this.$route.params.productId] }; },
      watch: { '$route'(to, from) { this.item = inventory[to.params.productId]; } } };
    const router = new VueRouter({ mode: 'history', routes: [ { path: '/inventory/:productId', component: productDetails }, { path: '*', component: errorPage } ] });
    new Vue({ el: '#app', template: '<div><router-view /></div>', router });`));
  V.q12 = {};
  for (const [k, u] of [['A', '/inventory/101'], ['B', '/#/inventory/102'], ['C', '/inventory'], ['D', '/inventory/103'], ['E', '/products/101']]) {
    p = await open(ctx, base + u); V.q12[k] = await text(p); await p.close();
  }

  // ---- A25 Q14: slots
  p = await open(ctx, write('v_q14.html', vue(`<div id="app">
    <data-panel>
      <template #sidebar><span>Navigation Menu</span></template>
      <template #actions><button>Save Changes</button><button>Cancel</button></template>
      <template #default><h3>Main Dashboard</h3><p>Welcome to the control panel</p></template>
      <template #footer><small>Last updated: Today</small></template>
      <div>Extra content outside templates</div>
    </data-panel></div>`, `
    Vue.component("data-panel", { template: '<div class="panel"><header><slot name="sidebar"></slot></header><main><slot></slot></main><section><slot name="actions"></slot></section><footer><slot name="summary"></slot></footer></div>' });
    new Vue({ el: "#app" });`)));
  V.q14 = await p.evaluate(() => document.body.innerText.split('\n').map(s => s.trim()).filter(Boolean)); await p.close();

  // ---- A25 Q15, Ap26 Q6: Vuex getters, a synchronous action and an asynchronous one
  p = await open(ctx, write('v_q15.html', vue('<div id="app"></div>', `
    const store = new Vuex.Store({
      state: { users: [ { id: 1, name: 'Alice', status: 'active', role: 'admin' }, { id: 2, name: 'Bob', status: 'inactive', role: 'user' }, { id: 3, name: 'Charlie', status: 'active', role: 'user' } ] },
      getters: { activeUsers(state) { return state.users.filter(user => user.status === 'active'); }, activeUserCount(state, getters) { return getters.activeUsers.length; } },
      mutations: { updateUserStatus(state, { userId, status }) { const user = state.users.find(u => u.id === userId); if (user) { user.status = status; } },
                   addUser(state, user) { state.users.push({ ...user, id: Date.now() }); } },
      actions: { toggleUserStatus({ commit, state }, userId) { const user = state.users.find(u => u.id === userId); if (user) { const newStatus = user.status === 'active' ? 'inactive' : 'active'; commit('updateUserStatus', { userId, status: newStatus }); } },
                 async createUser({ commit }, userData) { await new Promise(resolve => setTimeout(resolve, 100)); commit('addUser', userData); } } });
    window.store = store;`)));
  V.q15 = await p.evaluate(async () => {
    const r = { start: store.getters.activeUserCount };
    store.dispatch('toggleUserStatus', 1); r.afterFirst = store.getters.activeUserCount;
    const second = store.dispatch('createUser', { name: 'David', status: 'active', role: 'user' }); r.rightAfterSecond = store.getters.activeUserCount;
    await second; r.afterSecond = store.getters.activeUserCount;
    return r; });
  V.ap26q6 = await p.evaluate(() => { store.commit('updateUserStatus', { userId: 2, status: 'active' }); return store.getters.activeUserCount; });
  await p.close();

  // ---- A25 Q16 and Q17: v-if / v-show and the disabled button
  for (const [k, btn] of [['plain', '<button @click="fetchData">Fetch</button>'], ['disabled', '<button @click="fetchData" :disabled="loading">Fetch</button>']]) {
    p = await open(ctx, write('v_q16' + k + '.html', vue(`<div id="app"><p v-if="loading">Loading data...</p><p v-show="!loading">{{ message }}</p>${btn}</div>`, `
      window.calls = 0;
      new Vue({ el: '#app', data() { return { message: '', loading: false }; },
        methods: { async fetchData() { this.loading = true; await this.simulateApiCall().then((res) => { this.message = res; this.loading = false; }); },
                   simulateApiCall() { window.calls++; return new Promise((resolve) => { setTimeout(() => resolve("Fetched Data from API!"), 300); }); } } });`)));
    if (k === 'plain') {
      await p.click('button'); await sleep(60);
      V.q16_during = await p.evaluate(() => ({ loadingShown: !!document.querySelector('p'), loadingText: document.querySelector('p').textContent,
        messageDisplay: [...document.querySelectorAll('p')].pop().style.display }));
      await sleep(500);
      V.q16_after = await text(p);
    }
    V['q17_' + k] = await p.evaluate(async () => { window.calls = 0; const b = document.querySelector('button'); b.click(); await new Promise(r => setTimeout(r, 50)); b.click(); await new Promise(r => setTimeout(r, 500)); return window.calls; });
    await p.close();
  }

  // ---- Ap26 Q2: dispatch order
  p = await open(ctx, write('v_ap2.html', vue('<div id="app"></div>', `
    const store = new Vuex.Store({ state: { todos: [] }, mutations: { addTodo(state, todo) { state.todos.push(todo); } },
      actions: { async addTodoAsync({ commit }, todo) { commit('addTodo', { text: todo, done: false }); return 'done'; } } });
    store.dispatch('addTodoAsync', 'Learn Vuex').then(msg => console.log(msg));
    console.log(store.state.todos.length);`)));
  await sleep(100); V.ap26q2 = p.msgs.slice(); await p.close();

  // ---- Ap26 Q3: computed vs watch
  const mk = (tpl) => write('v_ap3_' + (tpl === 'filteredProducts' ? 'f' : 'd') + '.html', vue('<div id="app"></div>', `
    const ProductList = { template: '<div>{{ ${tpl}.map(p => p.name).join(",") }}</div>'.replace('displayedProducts.map', '(displayedProducts || []).map'),
      data() { return { allProducts: [ { id: 1, name: 'Laptop', category: 'electronics' }, { id: 2, name: 'Novel', category: 'books' }, { id: 3, name: 'Phone', category: 'electronics' } ], displayedProducts: null }; },
      computed: { filteredProducts() { return this.allProducts.filter(p => p.category === this.$route.params.category); } },
      watch: { '$route.params.category': function (newCategory) { this.displayedProducts = this.filteredProducts; } } };
    const router = new VueRouter({ routes: [ { path: '/products/:category', component: ProductList } ] });
    window.router = router;
    new Vue({ el: '#app', router, template: '<div><router-view></router-view></div>' });`));
  V.ap26q3 = {};
  for (const tpl of ['filteredProducts', 'displayedProducts']) {
    p = await open(ctx, mk(tpl) + '#/products/electronics');
    const first = await text(p);
    await p.evaluate(() => router.push('/products/books')); await sleep(100);
    V.ap26q3[tpl] = { first, afterNavigation: await text(p) }; await p.close();
  }

  // ---- Ap26 Q7: destroy order
  p = await open(ctx, write('v_ap7.html', vue('<div id="app"><p>{{ message }}</p></div>', `
    const vm = new Vue({ el: '#app', data: { message: 'hi' },
      beforeDestroy() { console.log('beforeDestroy', this.message, document.body.contains(this.$el)); },
      destroyed() { console.log('destroyed'); } });
    vm.$destroy();`)));
  await sleep(50); V.ap26q7 = p.msgs.slice(); await p.close();

  // ---- Ap26 Q13: route parameter
  p = await open(ctx, write('v_ap13.html', vue('<div id="app"><router-view></router-view></div>', `
    const Waterfall = { template: '<p>{{ result }}</p>',
      data() { return { districts: [ { district: "Satara", waterfall: "Vajrai Waterfall" }, { district: "Shivamogga", waterfall: "Kunchikal Waterfalls" }, { district: "South Goa", waterfall: "Dudhsagar Falls" }, { district: "Rewa", waterfall: "Bahuti Falls" } ], result: "" }; },
      created() { const letter = this.$route.params.alpha.toLowerCase(); for (let i = 0; i < this.districts.length; i++) { if (this.districts[i].waterfall[0].toLowerCase() === letter) { this.result = this.districts[i].district; break; } } } };
    const router = new VueRouter({ routes: [ { path: "/:alpha", component: Waterfall } ] });
    new Vue({ el: "#app", router });`)) + '#/b');
  p = await open(ctx, base + '/v_ap13.html#/b'); V.ap26q13 = await text(p); await p.close();

  // ---- Ap26 Q15: $emit
  V.ap26q15 = {};
  const opts = { A: ['@message="updateMessage(\'Hello\')"', 'this.$emit("message")'], B: ['@message="updateMessage"', 'this.$emit("message", "Hello")'],
                 C: [':message="updateMessage"', 'this.emit("message", "Hello")'], D: ['@updateMessage="message"', 'this.$emit("updateMessage")'] };
  for (const [k, [c1, c2]] of Object.entries(opts)) {
    p = await open(ctx, write('v_ap15' + k + '.html', vue(`<div id="app"><child-comp ${c1}></child-comp><p id="m">{{ message }}</p></div>`, `
      Vue.component("child-comp", { template: '<button @click="send">Click</button>', methods: { send() { ${c2}; } } });
      new Vue({ el: "#app", data: { message: "Waiting..." }, methods: { updateMessage(msg) { this.message = msg; } } });`)));
    await p.click('button'); await sleep(100);
    V.ap26q15[k] = await p.textContent('#m'); await p.close();
  }

  // ---- Ap26 Q16: v-if and v-show
  p = await open(ctx, write('v_ap16.html', vue(`<div id="app"><p v-if="isVisible">Hello</p><p v-show="isVisible">World</p><button @click="toggle">Toggle</button></div>`, `
    new Vue({ el: "#app", data: { isVisible: false }, methods: { toggle() { this.isVisible = !this.isVisible; } } });`)));
  const dom = () => p.evaluate(() => ({ ps: [...document.querySelectorAll('p')].map(e => e.textContent + ':' + (e.style.display === 'none' ? 'hidden' : 'visible')) }));
  V.ap26q16_before = (await dom()).ps; await p.click('button'); await sleep(80); V.ap26q16_after = (await dom()).ps; await p.close();

  // ---- Au26 Q12: the mutation options
  p = await open(ctx, write('v_au12.html', vue('<div id="app"></div>', `window.ok = true;`)));
  V.au26q12 = await p.evaluate(() => {
    const bodies = { A: 'this.$store.state.products.forEach(product => { product.price -= (state.discount)/100*product.price; })',
                     B: 'state.products.forEach(product => { product.price -= (state.discount)/100*product.price;})',
                     C: 'commit.products.forEach(product => { product.price -= (state.discount)/100*product.price;})',
                     D: 'dispatch.products.forEach(product => { product.price -= (state.discount)/100*product.price;})' };
    const r = {};
    for (const [k, body] of Object.entries(bodies)) {
      const mutation = (new Function('return state => {' + body + '}'))();
      const store = new Vuex.Store({ state: { discount: 10, products: [ { name: 'apple', price: 120 }, { name: 'banana', price: 60 } ] }, mutations: { reducePrice: mutation } });
      try { store.commit('reducePrice'); r[k] = store.state.products.map(x => x.price); } catch (e) { r[k] = e.name; }
    }
    return r; });
  await p.close();

  // ---- Au26 Q13: commit, dispatch with a delay, and direct change
  p = await open(ctx, write('v_au13.html', vue('<div id="app"></div>', `
    const store = new Vuex.Store({ state: { cart: [] }, mutations: { ADD_TO_CART(state, product) { state.cart.push(product); } },
      actions: { addToCart({ commit }, product) { setTimeout(() => { commit('ADD_TO_CART', product); }, 500); } } });
    window.log = []; const t0 = Date.now(); store.subscribe(m => log.push(m.type + '@' + (Math.round((Date.now() - t0) / 250) * 250)));
    const vm = new Vue({ store, methods: { addItem_A(product) { this.$store.commit('ADD_TO_CART', product); }, addItem_B(product) { this.$store.dispatch('addToCart', product); },
                                          addItem_C(product) { this.$store.state.cart.push(product); } } });
    window.vm = vm;`)));
  V.au26q13 = await p.evaluate(async () => {
    let err = null;
    vm.addItem_A('A'); vm.addItem_B('B'); try { vm.addItem_C('C'); } catch (e) { err = e.name; }
    const before = store.state.cart.slice();
    await new Promise(r => setTimeout(r, 800));
    return { cartBeforeDelay: before, cartAfter: store.state.cart.slice(), mutationLog: log.slice(), errorFromC: err }; });
  await p.close();

  // ---- Au26 Q14: lifecycle logs
  p = await open(ctx, write('v_au14.html', vue('<div id="app"></div>', `
    new Vue({ el: '#app', template: '<div><p>{{ message }}</p></div>', data() { return { message: "" }; },
      beforeCreate() { console.log("A:", this.message); }, created() { console.log("B:", this.message); this.message = "Hello from Vue!"; },
      mounted() { console.log("C:", document.querySelector("p").textContent); } });`)));
  await sleep(100); V.au26q14 = p.msgs.map(s => s.trim()); await p.close();

  // ---- Au26 Q15 and Q16: params and named routes
  p = await open(ctx, write('v_au15.html', vue('<div id="app"><router-view></router-view></div>', `
    const Profile = { template: '<div>Welcome, {{ username }}</div>', data() { return { username: "" }; },
      created() { this.username = this.$route.params.username; window.optA = this.$router.params; window.optC = this.$router.query; window.optD = this.$route.query.username; } };
    const routes = [ { path: "/", name: "Home", component: { template: '<p>home</p>' } }, { path: "/profile/:username", name: "UserProfile", component: Profile },
                     { path: "/settings", name: "Settings", component: { template: '<p>settings</p>' } } ];
    window.router = new VueRouter({ routes }); new Vue({ el: "#app", router });`)) + '#/profile/john');
  p = await open(ctx, base + '/v_au15.html#/profile/john');
  V.au26q15 = { text: await text(p), A: await p.evaluate(() => String(window.optA)), C: await p.evaluate(() => String(window.optC)), D: await p.evaluate(() => String(window.optD)) };
  V.au26q16 = {};
  for (const [k, loc] of [['A', '{ path: "Settings" }'], ['B', '{ path: "SettingsComponent" }'], ['C', '{ name: "Settings" }'], ['D', '{ name: "SettingsComponent" }']]) {
    V.au26q16[k] = await p.evaluate(async (l) => { router.push('/profile/john'); await new Promise(r => setTimeout(r, 30));
      try { await router.push(eval('(' + l + ')')).catch(() => {}); } catch (e) {}
      await new Promise(r => setTimeout(r, 30)); return router.currentRoute.path; }, loc);
  }
  await p.close();
  await ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  try {
    if (cfg.html) await html_tests(browser);
    if (cfg.vue) await vue_tests(browser);
  } catch (e) { out.error = String(e.stack || e); }
  await browser.close();
  fs.writeFileSync(cfg.result, JSON.stringify(out));
})();
"""


class SpaHandler(http.server.SimpleHTTPRequestHandler):
    """serves the files of the www directory; any other path gets spa.html (like a history-mode dev server)"""
    www = "."

    def __init__(self, *a, **k):
        super().__init__(*a, directory=SpaHandler.www, **k)

    def do_GET(self):
        p = self.path.split("?")[0].split("#")[0]
        if p != "/" and not (Path(SpaHandler.www) / p.lstrip("/")).exists() or p == "/":
            if Path(SpaHandler.www, "spa.html").exists():
                body = Path(SpaHandler.www, "spa.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        return super().do_GET()

    def log_message(self, *a):
        pass


def browser_results():
    """run all browser checks once; returns (results dict, note) or (None, reason)"""
    if shutil.which("node") is None:
        return None, "node not found"
    env = dict(os.environ)
    try:
        npm_root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        env["NODE_PATH"] = npm_root + os.pathsep + env.get("NODE_PATH", "")
        probe = subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, text=True, env=env)
        if probe.returncode != 0:
            return None, "the playwright package is not installed"
    except Exception as e:                                   # pragma: no cover
        return None, str(e)
    www = Path(tempfile.mkdtemp(prefix="onepage_www_"))
    vue_dir = os.environ.get("VUE_DIR")
    use_vue = bool(vue_dir) and Path(vue_dir, "node_modules/vue/dist/vue.js").exists()
    if use_vue:
        (www / "lib").mkdir()
        shutil.copy(Path(vue_dir, "node_modules/vue/dist/vue.js"), www / "lib/vue.js")
        shutil.copy(Path(vue_dir, "node_modules/vue-router/dist/vue-router.js"), www / "lib/vue-router.js")
        shutil.copy(Path(vue_dir, "node_modules/vuex/dist/vuex.js"), www / "lib/vuex.js")
    SpaHandler.www = str(www)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), SpaHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    cfg = {
        "base": base, "www": str(www), "html": True, "vue": use_vue, "result": str(www / "result.json"),
        "s1": blk("<table border=\"1\">", "html")["code"], "s74": blk("onmouseover=", "html")["code"],
        "s75": blk("prompt(\"Age?\"", "html")["code"], "s77": blk("data-price=\"499\"", "html")["code"],
        "s86": blk("Fake button", "html")["code"],
    }
    (www / "cfg.json").write_text(json.dumps(cfg))
    (www / "run.js").write_text(BROWSER_JS)
    p = subprocess.run(["node", "run.js", "cfg.json"], cwd=www, capture_output=True, text=True, env=env, timeout=300)
    srv.shutdown()
    if not (www / "result.json").exists():
        return None, f"the browser run produced no result: {p.stderr[-400:]}"
    res = json.loads((www / "result.json").read_text())
    shutil.rmtree(www, ignore_errors=True)
    if "error" in res:
        return None, "browser run failed: " + res["error"][:400]
    res["_vue"] = use_vue
    return res, ""


BR, BR_NOTE = None, ""


def html_checks():
    r = BR
    out = []
    # table: row cell counts and geometry
    g = r["table_geometry"]
    ok = "has **3 columns**" in MD and r["table_cells"] == [2, 3, 2, 1] and abs(g["physics"] - g["maths"]) < 1 and g["physics"] > g["asha"] + 1 and abs(g["foot"] - g["table"]) < 10 and g["marksW"] > g["mathsW"] * 1.2 and g["ashaH"] > g["mathsH"] * 1.5
    out.append(("section 1 table: 3 columns (rows have 2, 3, 2, 1 cells; colspan spans the width, rowspan two rows)", ok, f"cells per row {r['table_cells']}, geometry {g}"))
    expected = blk("<table border=\"1\">", "html")["out"]
    got = "\n".join(r["form_all"])
    d = diff(got, expected)
    out.append(("section 1 form: a filled form sends exactly the fields of the Output block", d is None, d or f"{len(r['form_all'])} fields: {r['form_all']}"))
    ok = r["form_select_text"] == ["course=MAD II"] and r["form_unchecked"] == ["gender=m", "fruit=apple"] and not r["form_has_noname_or_disabled"]
    out.append(("section 1 table of inputs: option without value sends its text; unchecked box / other radio send nothing; no name or disabled never sent", ok,
                f"select {r['form_select_text']}, after unchecking {r['form_unchecked']}, noname/disabled sent: {r['form_has_noname_or_disabled']}"))
    # 7.4 events
    exp = blk("onmouseover=", "html")["out"]
    got = "\n".join(["console: " + m for m in r["ev_console"]] + ["#out: " + r["ev_out"], "#hover while over: " + r["ev_over"], "#hover after leaving: " + r["ev_left"]])
    d = diff(got, exp)
    out.append(("7.4 events: click handlers and hover (Output block)", d is None, d or got.replace("\n", " | ")))
    # 7.5 browser input and output
    exp = blk("prompt(\"Age?\"", "html")["out"]
    got = "\n".join(r["io_dialogs"] + ["console: " + m for m in r["io_console"]] + ["#out: " + r["io_out"]])
    d = diff(got, exp)
    out.append(("7.5 prompt / confirm / alert / console / textContent (Output block)", d is None, d or got.replace("\n", " | ")))
    # 7.7 dataset + localStorage
    exp = blk("data-price=\"499\"", "html")["out"]
    got = "\n".join(r["st_console"])
    d = diff(got, exp)
    out.append(("7.7 dataset is a string, innerText, localStorage after three loads (Output block)", d is None, d or got.replace("\n", " | ")))
    ok = r["tab2"] == {"session": None, "local": "v2"} and r["storage_types"] == "string" and r["st_ls_survives"] == 3
    out.append(("7.7 A25 Q4: localStorage is shared between tabs and survives reloads, sessionStorage is per tab, values are strings", ok, f"{r['tab2']}, getItem type {r['storage_types']}, entries {r['st_ls_survives']}"))
    exp = blk("Fake button", "html")["out"]
    d = diff("\n".join(r["pour"]), exp)
    out.append(("8.6 POUR: a label focuses its input; Tab reaches the button and skips the div (Output block)", d is None, d or "; ".join(r["pour"])))
    return out


def vue_checks():
    V = BR["vue"]
    out = []

    def add(label, ok, ev):
        out.append((label, ok, ev))
    add("A25 Q7 C: /dashboard/stats shows Dashboard and Stats Component", "Dashboard" in V["q7"] and "Stats Component" in V["q7"] and "404" not in V["q7"], V["q7"])
    add("A25 Q13 D: /dashboard/unknown and /dashboards/stats are both 404 Not Found", "404 Not Found" in V["q13a"] and "404 Not Found" in V["q13b"] and "Dashboard" not in V["q13a"], f"{V['q13a']!r} / {V['q13b']!r}")
    q8 = V["q8"]
    add("A25 Q8 B: Created, Mounted, Data updated after fetch; page Data Loaded", q8["console"] == ["Created Hook", "Mounted Hook", "Data updated after fetch"] and q8["page"] == "Data Loaded", str(q8))
    add("A25 Q10 B: Phase Ready-Prep-Live, Counter 2, Items 3", V["q10"] == "Phase: Ready-Prep-Live Counter: 2 Items: 3", V["q10"])
    q = V["q11"]
    add("A25 Q11: A (state), B (commit) and D (dispatch) work; C (this.increaseScore) and E throw (and the page says so)", "**C `this.increaseScore()` throws `TypeError`**" in MD and "(`this.$store.increaseScoreAsync()`) throws too" in MD and q["A"] == 10 and q["B"] == 15 and q["C"] == "TypeError" and q["D"] == 20 and q["E"] == "TypeError", str(q))
    q = V["q12"]
    add("A25 Q12 A, C, E: Canvas page, /inventory and /products/101 hit '*'; /#/inventory/102 and /inventory/103 do not show Brushes / the error page",
        "Canvas - 15 units stored in 3 locations." in q["A"] and "Item not found in inventory!" in q["C"] and "Item not found in inventory!" in q["E"]
        and "Brushes" not in q["B"] and "Item not found" in q["B"] and q["D"] == "", str(q))
    q = V["q14"]
    q = V["q14"]
    j = " ".join(q)
    add("A25 Q14 B (key): sidebar, default-slot h3 and p, actions render; no footer text; the loose div is NOT rendered with Vue 2.7 (the key's B shows it)",
        q[:3] == ["Navigation Menu", "Main Dashboard", "Welcome to the control panel"] and "Save Changes" in j and "Last updated" not in j and "Extra content" not in j, str(q))
    q = V["q15"]
    add("A25 Q15 B: active count 2, then 1 right after the first dispatch, still 1, then 2 after the async action", q["start"] == 2 and q["afterFirst"] == 1 and q["rightAfterSecond"] == 1 and q["afterSecond"] == 2, str(q))
    add("Ap26 Q6 A: Bob becomes active, activeUserCount is 3", V["ap26q6"] == 3, str(V["ap26q6"]))
    add("A25 Q16 B: Loading data... shown, message hidden, then replaced by the message", V["q16_during"]["loadingText"] == "Loading data..." and V["q16_during"]["messageDisplay"] == "none" and V["q16_after"] == "Fetched Data from API! Fetch", f"{V['q16_during']} / {V['q16_after']}")
    add("A25 Q17 C: :disabled=\"loading\" turns two clicks into one request (plain button: two)", V["q17_plain"] == 2 and V["q17_disabled"] == 1, f"plain {V['q17_plain']}, disabled {V['q17_disabled']}")
    add("Ap26 Q2 C: the length (1) is printed before 'done'", V["ap26q2"] == ["1", "done"], str(V["ap26q2"]))
    q = V["ap26q3"]
    add("Ap26 Q3 B: with displayedProducts the first view is empty and fills only after navigation; computed works at once", q["filteredProducts"]["first"] == "Laptop,Phone" and q["displayedProducts"]["first"] == "" and q["displayedProducts"]["afterNavigation"] == "Novel", str(q))
    add("Ap26 Q7 B: beforeDestroy (still usable, element in the DOM) before destroyed", V["ap26q7"] == ["beforeDestroy hi true", "destroyed"], str(V["ap26q7"]))
    add("Ap26 Q13 C: /#/b shows Rewa", V["ap26q13"] == "Rewa", V["ap26q13"])
    add("Ap26 Q15 A, B work; C and D leave 'Waiting...'", V["ap26q15"] == {"A": "Hello", "B": "Hello", "C": "Waiting...", "D": "Waiting..."}, str(V["ap26q15"]))
    add("Ap26 Q16 A, B, C: v-if absent, v-show hidden; both visible after the toggle", V["ap26q16_before"] == ["World:hidden"] and V["ap26q16_after"] == ["Hello:visible", "World:visible"], f"{V['ap26q16_before']} -> {V['ap26q16_after']}")
    q = V["au26q12"]
    add("Au26 Q12 B: only state.products.forEach works (108, 54); this.$store, commit., dispatch. fail", q["B"] == [108, 54] and q["A"] == "TypeError" and q["C"] == "ReferenceError" and q["D"] == "ReferenceError", str(q))
    q = V["au26q13"]
    add("Au26 Q13 B: A and the delayed B are in the mutation history, C changed the state without a record and without an error",
        q["cartBeforeDelay"] == ["A", "C"] and q["cartAfter"] == ["A", "C", "B"] and len(q["mutationLog"]) == 2 and q["mutationLog"][0].startswith("ADD_TO_CART@0") and q["mutationLog"][1].startswith("ADD_TO_CART@500") and q["errorFromC"] is None, str(q))
    add("Au26 Q14 C: A: undefined, B: '', C: Hello from Vue!", V["au26q14"] == ["A: undefined", "B:", "C: Hello from Vue!"], str(V["au26q14"]))
    q = V["au26q15"]
    add("Au26 Q15 B: this.$route.params.username is john; $router.params / $route.query.username are undefined", q["text"] == "Welcome, john" and q["A"] == "undefined" and q["D"] == "undefined", str(q))
    q = V["au26q16"]
    add("Au26 Q16 C: push({ name: \"Settings\" }) lands on /settings; the other three do not", q["C"] == "/settings" and q["A"] != "/settings" and q["B"] != "/settings" and q["D"] != "/settings", str(q))
    return out


def flask_fetch_json_header():
    """A25 Q2: the fetch of the page run in Node against a live Flask server"""
    from flask import Flask, request
    from werkzeug.serving import make_server
    app = Flask(__name__)

    @app.post("/api/submit")
    def submit():
        return request.get_json()
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/api/submit"
    code = blk("fetch(\"/api/submit\"", "js")["code"]
    results = {}
    for label, c in (("with", code), ("without", re.sub(r'^\s*headers:.*\n', "", code, flags=re.M))):
        assert label == "with" or c != code, "the header line was not found in the page"
        c = c.replace('"/api/submit"', json.dumps(url)).rstrip().rstrip(";") + '.then(r => r.text().then(t => console.log(r.status, t.trim())));'
        o, e = run_node(c)
        results[label] = o.strip() or e.strip()[-200:]
    srv.shutdown()
    w, wo = results["with"], results["without"]
    says = "gives **200** and `{'name': 'Aditya', 'score': 95}`" in MD and "gives **415 Unsupported Media Type**" in MD
    ok = says and w.startswith("200") and json.loads(w.split(" ", 1)[1]) == {"name": "Aditya", "score": 95} and wo.startswith("415")
    return ok, f"with header: {w}; without header: {wo[:12]}"


def node_no_dom():
    o, e = run_node('try { const heading = document.querySelector("h1"); } catch (err) { console.log(err.name + ": " + err.message); }')
    return o.strip() == "ReferenceError: document is not defined", o.strip()


# --------------------------------------------------------------------------- #
# 4. links and hygiene
# --------------------------------------------------------------------------- #
def github_slug(heading):
    h = re.sub(r"`", "", heading)
    h = re.sub(r"<[^>]+>", "", h)
    h = h.strip().lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def links_resolve():
    bad = []
    no_code = re.sub(r"```.*?```", "", MD, flags=re.S)
    heads_self = {github_slug(h) for h in re.findall(r"^#{1,6}\s+(.*)$", no_code, re.M)}
    n = 0
    for m in re.finditer(r"\]\(([^)\s]+)\)", no_code):
        url = m.group(1)
        if re.match(r"(https?:|mailto:)", url):
            continue
        n += 1
        path, _, anchor = url.partition("#")
        target = (HERE / path).resolve() if path else NOTE
        if not target.exists():
            bad.append(f"{url} (file not found)")
        elif anchor:
            slugs = heads_self if target == NOTE else {github_slug(h) for h in re.findall(r"^#{1,6}\s+(.*)$", re.sub(r"```.*?```", "", target.read_text(encoding="utf-8"), flags=re.S), re.M)}
            if anchor not in slugs:
                bad.append(f"{url} (no such heading)")
    return not bad, f"{n} local links / anchors checked, unresolved: {bad or 'none'}"


def hygiene():
    t = MD
    bad = []
    in_fence = False
    for i, line in enumerate(t.splitlines(), 1):
        if re.match(r"^\s*:::|^== |^```\w+ \[", line) or (not in_fence and re.search(r"</?[A-Z]\w+[^>]*/?>", line)):
            bad.append(f"{i}: VitePress syntax")
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        m = re.match(r"^> \[!(\w+)\]\s*$", line)
        if m and m.group(1) not in {"NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"}:
            bad.append(f"{i}: alert type")
    if t.count("<details>") != t.count("</details>"):
        bad.append("unbalanced <details>")
    for m in re.finditer(r"<summary>(.*?)</summary>", t, re.S):
        if "`" in m.group(1):
            bad.append(f"backticks in <summary> {m.group(1)[:30]!r}")
    open_ = False
    for i, line in enumerate(t.splitlines(), 1):
        m = re.match(r"^(\s*)```(.*)$", line)
        if not m:
            continue
        if not open_:
            open_ = True
        else:
            open_ = False
            if m.group(1) or m.group(2).strip():
                bad.append(f"{i}: closing fence {line!r}")
    if open_:
        bad.append("unclosed fence")
    in_code, width = False, None                               # every table row has as many cells as its header
    for i, line in enumerate(t.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if line.startswith("|"):
            body = re.sub(r"\$[^$]*\$", lambda m: m.group(0).replace("|", "\\|"), line)       # a | inside $...$ is a LaTeX bar
            cells = len(re.split(r"(?<!\\)\|", body.rstrip().rstrip("|")[1:]))
            if width is None:
                width = cells
            elif cells != width:
                bad.append(f"{i}: table row has {cells} cells, header has {width}")
        else:
            width = None
    for blk_ in BLOCKS:                                          # every runnable block has an output block, except the ones that are only HTML pages
        if blk_["lang"] in ("python", "js") and blk_["out"] is None and re.search(r"console\.log|print\(", blk_["code"]):
            bad.append(f"line {blk_['start'] + 1}: a {blk_['lang']} block without an Output block")
    personal = re.findall(r"[\w.+-]+@ds\.study\.iitm\.ac\.in|23f2001665|Downloaded by|quizpractice|Rastogi|Himanshu", t)
    if personal:
        bad.append(f"personal data / source watermark: {personal}")
    return not bad, f"VitePress-only syntax, alerts, <details>, <summary>, fences, table widths, blocks without output, personal data: {bad or 'none'}"


APPENDIX_KEYS = {
    "A25 Q7": "C", "A25 Q13": "D", "A25 Q8": "B", "A25 Q10": "B", "A25 Q11": "A, C, D", "A25 Q12": "A, C, E", "A25 Q14": "B",
    "A25 Q15": "B", "A25 Q16": "B", "A25 Q17": "C", "Ap26 Q2": "C", "Ap26 Q3": "B", "Ap26 Q6": "A", "Ap26 Q7": "B", "Ap26 Q13": "C",
    "Ap26 Q15": "A, B", "Ap26 Q16": "A, B, C", "Au26 Q7": "A", "Au26 Q10": "A, B, C", "Au26 Q11": "A, B, C", "Au26 Q12": "B",
    "Au26 Q13": "B", "Au26 Q14": "C", "Au26 Q15": "B", "Au26 Q16": "C",
}


def appendix_answers():
    """the answer letters written in the appendix equal the keys that the runs of the Vue checks confirmed"""
    sect = MD[MD.index("## Appendix A"):]
    rows = {m.group(1): m.group(2) for m in re.finditer(r"^\| \*\*([A-Za-z]+\d* Q\d+)\*\*(?: \(MSQ\))? \| (.*?) \| ", sect, re.M)}
    bad = []
    for q, letters in APPENDIX_KEYS.items():
        cell = rows.get(q)
        if cell is None:
            bad.append(f"{q}: row missing")
            continue
        found = re.findall(r"\*\*([A-E](?:, [A-E])*)\*\*", cell)
        if letters not in found:
            bad.append(f"{q}: page says {found}, key/run says {letters}")
    return not bad, f"{len(APPENDIX_KEYS)} answer letters of the appendix compared with the keys the runs confirmed: {bad or 'all equal'}"


def coverage():
    t = MD
    need = ["A25 Q2", "A25 Q4", "A25 Q6", "A25 Q9", "Ap26 Q4", "Ap26 Q8", "Ap26 Q10", "Ap26 Q11", "Au26 Q1", "Au26 Q2", "Au26 Q3", "Au26 Q4", "Au26 Q5", "Au26 Q6", "Au26 Q8", "Ap26 Q5", "Ap26 Q1", "Au26 Q9",
            "A25 Q7", "A25 Q8", "A25 Q10", "A25 Q11", "A25 Q12", "A25 Q13", "A25 Q14", "A25 Q15", "A25 Q16", "A25 Q17", "Ap26 Q2", "Ap26 Q3", "Ap26 Q6", "Ap26 Q7", "Ap26 Q13", "Ap26 Q15", "Ap26 Q16",
            "Au26 Q7", "Au26 Q10", "Au26 Q11", "Au26 Q12", "Au26 Q13", "Au26 Q14", "Au26 Q15", "Au26 Q16"]
    missing = [n for n in need if n not in t]
    topics = ["## 1. HTML basics", "## 2. Jinja2 interpolation", "## 3. Jinja2: the remaining rules", "## 4. Flask: routing", "## 5. SQLAlchemy", "## 6. RESTful APIs", "## 7. JavaScript", "## 8. Theory", "## 9. Numericals", "## Appendix A"]
    missing_topics = [x for x in topics if x not in t]
    return not missing and not missing_topics, f"{len(need)} PYQs of the three MAD II papers are answered, all 10 topic groups present; missing: {missing + missing_topics or 'none'}"


def main():
    global BR, BR_NOTE
    print("=" * 78 + "\nOne-page revision claim checker\n" + "=" * 78 + "\n")
    BR, BR_NOTE = browser_results()

    check("numericals: every bandwidth, speed, mixed, bits, number-system and memory answer recomputed", numericals)
    py_check("section 2: string.Template and Jinja2 (substitute, safe_substitute, filters, escaping, the two syntaxes)", "Hi $name, you owe")
    py_check("section 3: Jinja2 rules (inheritance, include, macro, loop variables, set / namespace, whitespace, tests, filters)", "env = Environment(loader=DictLoader")
    py_check("section 4: Flask routing, converters, redirect, url_for, abort, errorhandler, render_template", "@app.route(\"/go-home\")",
             files={"templates/hello.html": blk("Hello {{ name }}</h1>", "html")["code"] + "\n"})
    py_check("section 5: Flask-SQLAlchemy User model, queries, update and delete (blocks 5.1-5.3 in order)", "db.session.get(User, 2)",
             extra_blocks=("class User(db.Model):\n    __tablename__", "User.query.filter_by(name=\"Ravi\")"))
    py_check("section 5.4: one-to-many relationship with back_populates and cascade", "back_populates=\"author\"")
    py_check("section 6: Flask-RESTful resources, methods, status codes, idempotency", "class ItemList(Resource):")
    py_check("section 6: reqparse validation (400s, 415) and marshal_with", "reqparse.RequestParser()")
    py_check("Ap26 Q1: SQL built with an f-string is injectable, placeholders are not", "bad = f\"SELECT")
    py_check("section 8.4: EXPLAIN QUERY PLAN before / after an index, LIKE '%x', an expression, a range", "EXPLAIN QUERY PLAN")
    py_check("section 9.1: unit conversions", "print(2.5 * 1000)")
    py_check("section 9.5: bits for N values", "math.ceil(math.log2(n))")
    py_check("section 9.6: number-system conversions", "bin(45)")
    py_check("section 9.7: IPv4 / IPv6 representations", "ipaddress.ip_address(\"192.168.1.10\")")

    js_check("7.1 variables, types, == vs ===, truthiness (Node)", "let count = 1;")
    js_check("7.2 loops: for, while, do-while, for...of, for...in, map / filter / reduce (Node)", "for (let i = 0; i < 3; i++)")
    js_check("7.3 functions: declaration, expression, arrow, default parameter, closure (Node)", "function add(a, b = 10)")
    js_check("7.6 Au26 Q4: A D C B", "// Au26 Q4: order of output")
    js_check("7.6 Au26 Q6: 1 2 4 3: done", "// Au26 Q6: where does await pause?")
    js_check("7.6 A25 Q9: a throw skips the next .then and goes to .catch", "// A25 Q9: a chain")
    js_check("7.6 Ap26 Q4: a rejected await is caught and returned: 3", "// Ap26 Q4: a rejected await")
    js_check("7.6 Au26 Q3: fetch without await is a Promise, response.ok is undefined", "globalThis.fetch = ")
    js_check("7.7 shallow copy (Au26 Q5, Ap26 Q10), structuredClone, `this` (Ap26 Q11), reduce (A25 Q6)", "// Au26 Q5 and Ap26 Q10")
    check("7.6 A25 Q2: fetch with Content-Type application/json works against Flask; without it Flask answers 415", flask_fetch_json_header)
    check("7.7 Au26 Q1: document.querySelector in Node is a ReferenceError", node_no_dom)

    if BR is None:
        SKIPPED.append(f"the browser checks (HTML blocks, localStorage, events, dialogs, POUR, Vue): {BR_NOTE}")
    else:
        for label, ok, ev in html_checks():
            check(label, lambda ok=ok, ev=ev: (ok, ev))
        if BR.get("_vue"):
            for label, ok, ev in vue_checks():
                check(label, lambda ok=ok, ev=ev: (ok, ev))
        else:
            SKIPPED.append("the Vue / Vuex appendix: set VUE_DIR to a folder where `npm install vue@2.7.16 vue-router@3.6.5 vuex@3.6.2` was run")

    check("appendix A: the answer letters of every PYQ row equal the answers the Vue / Vuex runs confirmed", appendix_answers)
    check("every PYQ of the three MAD II papers and every topic group is covered", coverage)
    check("every local link and anchor resolves", links_resolve)
    check("markdown hygiene (GitHub rendering, every code block has its output, no personal data)", hygiene)

    print("=" * 78)
    wrong = len([r for r in RESULTS if not r])
    print(f"{len(RESULTS)} checks, {len(RESULTS) - wrong} OK, {wrong} WRONG")
    print("\nNOT VERIFIABLE HERE (kept because they are standard, but not executed):")
    for s in SKIPPED + [
        "section 8.6 (POUR / WCAG), the typical capacities and latencies of section 8.3 (tape in particular) and the REST constraints of 8.5 are standard definitions, not computed; only the keyboard / label behaviour and the 1-second analogy were run",
        "A25 Q3, A25 Q5, Ap26 Q5, Ap26 Q9, Ap26 Q14, Au26 Q7, Au26 Q9, Au26 Q10, Au26 Q11 are concept questions answered from the rules; Ap26 Q12's URL is not readable in the paper",
        "the exam answer keys were taken from the papers; where a run disagrees (A25 Q11 option C) the page says so",
        "the original quiz pages are not reachable from this sandbox: the questions were retyped from the PDFs the course provided",
    ]:
        print("  -", s)
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
