// Walks through the guide without a browser: it chooses the first card, presses "Show graph", lets the years pass, and begins again.
const calls = [];
class Part {
  constructor(tag) { Object.assign(this, { tag, children: [], heard: {}, dataset: {}, style: {}, className: "", own: "", hidden: false, disabled: false }); }
  get textContent() { return this.own + this.children.map((c) => (typeof c === "string" ? c : c.textContent)).join(""); }
  set textContent(t) { this.own = t; this.children = []; }
  get classList() {
    const all = () => new Set(this.className.split(" ").filter(Boolean)), put = (s) => { this.className = [...s].join(" "); };
    return { add: (c) => put(all().add(c)), contains: (c) => all().has(c), toggle: (c, on) => { const s = all(); if (on) s.add(c); else s.delete(c); put(s); } };
  }
  setAttribute(name, value) { this[name] = value; }
  appendChild(e) { this.children.push(e); return e; }
  append(...all) { this.children.push(...all); }
  prepend(...all) { this.children = [...all, ...this.children.filter((c) => !all.includes(c))]; }
  replaceChildren() { this.children = []; this.own = ""; }
  after() {}
  addEventListener(what, act) { (this.heard[what] ||= []).push(act); }
  tell(what) { for (const act of this.heard[what] || []) act({}); }
  focus() { document.activeElement = this; }
}
const parts = {}, waiting = [];
const inside = (e) => [e, ...e.children.filter((c) => c instanceof Part).flatMap(inside)];
global.document = { body: { clientWidth: 800, scrollHeight: 600 }, createElement: (t) => new Part(t), getElementById: (id) => (parts[id] ||= new Part("div")) };
global.window = { addEventListener() {} };
global.requestAnimationFrame = (act) => waiting.push(act);
global.setInterval = () => 1; global.clearInterval = () => {};
const { start } = require("../src/pymacro101/web/live.js");
let picture = null;
const page = JSON.parse(require("fs").readFileSync(0, "utf8")), get = (id) => document.getElementById(id);
start(page, { react: (chart, data, layout) => { picture = { data, layout }; }, purge() {} });
const seen = [];
function look() {
  while (waiting.length) waiting.shift()();
  const shown = get("chart").hidden ? [] : [...new Set(picture.data.filter((t) => t.visible !== false).map((t) => +(t.xaxis.slice(1) || 1)))].sort();
  const rows = get("sliders").hidden ? 0 : get("sliders").children.filter((r) => !r.hidden && r.className.startsWith("row")).length;
  const cards = inside(get("equations")).filter((e) => e.className.startsWith("card ") && !e.hidden);
  const read = inside(get("equations")).filter((e) => e.className === "said" && !e.hidden && e.textContent).map((e) => e.textContent);
  seen.push({ shown, rows, equations: cards.map((c) => +/at(\d)/.exec(c.className)[1]), read, title: get("title").textContent, story: get("story").textContent, cards: get("cards").hidden ? [] : get("cards").children.map((c) => c.textContent) });
}
const press = (box, words) => inside(get(box)).find((e) => e.tag === "button" && e.textContent.includes(words)).tell("click");
look();
const brief = page.guide.steps.length === 1;           // a second question opens all four graphs at once
press("cards", page.guide.choices[0].name.slice(1, 8)); look();
for (const n of brief ? [] : [2, 3, 4]) { press("guide", "Show graph " + n); look(); }
const years = inside(get("sliders")).find((e) => e.className.includes("clock")).children[1];
years.value = page.clock.last; years.tell("input"); look();
get("reset").tell("click"); look();
press("guide", brief ? "Ask me again" : "Tell the story again"); look();
process.stdout.write(JSON.stringify(seen));
