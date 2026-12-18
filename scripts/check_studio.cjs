// Serve all four routes from memory. No listener, learner account or remote page.
const { chromium } = require("playwright");
const { execFileSync } = require("node:child_process");
const assert = require("node:assert/strict");
const { readFile } = require("node:fs/promises");
const pages = JSON.parse(execFileSync("python3", ["-c",
  "from studio.__main__ import pages; import json; print(json.dumps({k:[v[0],v[1].decode()] for k,v in pages().items()}))"
], { maxBuffer: 16 * 1024 * 1024 }));
const data = JSON.parse(pages["/catalog.json"][1]);

async function visit(browser, width, route) {
  const page = await browser.newPage({ viewport: { width, height: 850 } });
  page.setDefaultTimeout(5000);
  page.on("pageerror", error => { console.error(error); process.exitCode = 1; });
  await page.route("**/*", request => {
    const url = new URL(request.request().url());
    const file = url.origin === "http://studio.invalid" && pages[url.pathname];
    return file ? request.fulfill({ contentType: file[0], body: file[1] }) : request.abort();
  });
  await page.goto("http://studio.invalid/#" + route);
  await page.waitForSelector("main h1");
  return page;
}

async function layout(page) {
  assert.equal(await page.locator("main h1").count(), 1, page.url());
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), page.url());
}

async function journey(browser, width, role) {
  const p = await visit(browser, width, "paths/" + role.id);
  await p.click("#choose");
  assert.equal(await p.locator("#sequence a").count(), role.practice.length);
  await layout(p);
  await p.click("#sequence a:first-child");
  await p.click("#complete");
  await p.reload();
  await p.waitForSelector("#complete");
  assert.match(await p.innerText("#complete"), /Undo/);
  const original = p.url();
  await p.focus(".skip");
  await p.keyboard.press("Enter");
  assert.equal(p.url(), original);
  assert.equal(await p.evaluate(() => document.activeElement.id), "main");
  await p.click('nav a[href="#map"]');
  await p.click(".hero .btn");
  await p.waitForSelector("#complete");
  assert.equal(decodeURIComponent(p.url().split("#read/")[1]), role.practice[1]);
  await p.click('article a[href^="#portfolio/"]');
  await p.locator("#fields textarea").nth(1).fill("Paired evidence");
  await p.reload();
  await p.click("#preview");
  assert.match(await p.innerText("#draft"), /Paired evidence/);
  await layout(p);
  const [download] = await Promise.all([p.waitForEvent("download"), p.click("#download")]);
  const text = await readFile(await download.path(), "utf8");
  assert.ok(text.includes(role.title) && text.includes("Paired evidence"));
  await p.keyboard.press("/");
  await p.waitForSelector("#finder[open]");
  assert.equal(await p.evaluate(() => document.activeElement.id), "query");
  await p.keyboard.press("Escape");
  await p.waitForSelector("#finder", { state:"hidden" });
  await p.close();
}

async function run() {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    for (const width of [390, 1280]) {
      for (const role of data.paths) await journey(browser, width, role);
      console.log(width, data.paths.length, "journeys passed");
    }
    const p = await visit(browser, 390, "read/curriculum%2Flab-references.md");
    assert.equal(await p.locator("th:not([scope=col])").count(), 0);
    const checks = await p.getByRole("link", {name:"Check", exact:true}).evaluateAll(links => links.map(a => a.hash));
    assert.equal(checks.length, data.items.filter(i => i.kind === "Lab").length);
    for (const hash of checks) {
      await p.evaluate(h => { location.hash = h; }, hash);
      await p.waitForFunction(h => document.querySelector("#complete") &&
        document.querySelector("article a[href^='#portfolio/']").hash.split("/")[1] === h.split("/")[1] &&
        document.activeElement.id === "section-" + h.split("/")[2], hash);
      await layout(p);
    }
    console.log(checks.length, "lab check links passed");
  } finally {
    await browser.close();
  }
}
run().catch(error => {console.error(error); process.exitCode=1;});
