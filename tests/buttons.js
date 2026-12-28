// Walks through the steps without a browser: opens them, presses Next and Back, moves a slider, and goes back to the whole graph.
class Part {
  constructor(tag) { Object.assign(this, { tag, children: [], heard: {}, dataset: {}, style: {}, className: "", own: "", hidden: false, disabled: false }); }
  get textContent() { return this.own + this.children.map((c) => (typeof c === "string" ? c : c.textContent)).join(""); }
  set textContent(t) { this.own = t; this.children = []; }
  get classList() { const all = () => new Set(this.className.split(" ").filter(Boolean)), put = (s) => { this.className = [...s].join(" "); }; return { add: (c) => put(all().add(c)), contains: (c) => all().has(c), toggle: (c, on) => { const s = all(); if (on) s.add(c); else s.delete(c); put(s); } }; }
  setAttribute(name, value) { this[name] = value; }
  appendChild(e) { this.children.push(e); return e; } append(...all) { this.children.push(...all); } prepend(...all) { this.children = [...all, ...this.children]; }
  replaceChildren() { this.children = []; this.own = ""; } after() {}
  addEventListener(what, act) { (this.heard[what] ||= []).push(act); } tell(what) { for (const act of this.heard[what] || []) act({}); }
  focus() { document.activeElement = this; }
}
const parts = {}, waiting = [], inside = (e) => [e, ...e.children.filter((c) => c instanceof Part).flatMap(inside)];
global.document = { body: { clientWidth: 800, scrollHeight: 600 }, createElement: (t) => new Part(t), getElementById: (id) => (parts[id] ||= new Part("div")) };
global.window = { addEventListener() {} }; global.requestAnimationFrame = (act) => waiting.push(act); global.setInterval = () => 1; global.clearInterval = () => {};
const { start } = require("../src/pymacro101/web/live.js"), get = (id) => document.getElementById(id);
const { page, slider, to } = JSON.parse(require("fs").readFileSync(0, "utf8"));
let picture = null;
start(page, { react: (chart, data, layout) => { picture = { data, layout }; }, purge() {} });
const seen = [];
function look(what) {
  while (waiting.length) waiting.shift()();
  const shown = (e) => e.hidden ? [] : [e, ...e.children.filter((c) => c instanceof Part).flatMap(shown)];
  const on = shown(get("tell")).find((e) => e.className === "one on"), buttons = shown(get("tell")).filter((e) => e.tag === "button");
  seen.push({ what, name: on ? on.children[0].textContent : null, buttons: buttons.map((b) => b.textContent + (b.disabled ? " (off)" : "")), story: !get("story").hidden, equations: get("equations").innerHTML, panels: [...new Set(picture.data.filter((t) => t.visible !== false).map((t) => t.xaxis))].sort() });
}
const press = (words) => { inside(get("tell")).find((e) => e.tag === "button" && e.textContent === words).tell("click"); look(words); };
look("open"); press("Step by step"); press("Next"); press("Next"); press("Back"); press("Next"); press("Next"); press("Next");
const row = inside(get("sliders")).find((e) => e.id === "s-" + slider); row.value = to; row.tell("input"); look("slider");
press("Whole graph");
get("reset").tell("click"); look("reset");
process.stdout.write(JSON.stringify(seen));
