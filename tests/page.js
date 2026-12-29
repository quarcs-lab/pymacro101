// Opens the whole page of each job without a browser, presses what the job says, and writes what stands on the page after each step.
const calls = [];
class Part {                                       // the few abilities of a page element that live.js uses
  constructor(tag) { Object.assign(this, { tag, children: [], heard: {}, dataset: {}, style: {}, className: "", textContent: "", hidden: false, disabled: false }); }
  get classList() {
    const all = () => new Set(this.className.split(" ").filter(Boolean)), put = (s) => { this.className = [...s].join(" "); };
    return { add: (c) => put(all().add(c)), contains: (c) => all().has(c), toggle: (c, on) => { const s = all(); if (on) s.add(c); else s.delete(c); put(s); } };
  }
  setAttribute(name, value) { this[name] = value; }
  appendChild(e) { this.children.push(e); return e; }
  append(...all) { this.children.push(...all); }
  prepend(...all) { this.children = [...all, ...this.children.filter((c) => !all.includes(c))]; }
  replaceChildren() { this.children = []; }
  after() {}
  addEventListener(what, act) { (this.heard[what] ||= []).push(act); }
  tell(what) { if (!this.disabled) for (const act of this.heard[what] || []) act({}); }
  click() { this.tell("click"); }
  focus() { document.activeElement = this; }
}
let parts, waiting;
global.document = {
  body: { clientWidth: 800, scrollHeight: 600 },
  createElement: (tag) => new Part(tag),
  getElementById: (id) => (parts[id] ||= Object.values(parts).flatMap(inside).find((e) => e.id === id) || new Part("div")),
};
const inside = (e) => [e, ...(e.children || []).filter((c) => c instanceof Part).flatMap(inside)];
global.window = { addEventListener() {} };
global.requestAnimationFrame = (act) => waiting.push(act);
let timers = [];
global.setInterval = (act) => timers.push(act);    // a year passes when the job says so
global.clearInterval = (n) => { if (n) timers[n - 1] = null; };
const { start } = require("../src/pymacro101/web/live.js");

const answers = JSON.parse(require("fs").readFileSync(0, "utf8")).map(({ page, steps }) => {
  parts = {}; waiting = []; timers = [];
  let picture = null;
  const get = (id) => document.getElementById(id);
  const find = (kind) => inside(get("sliders")).find((e) => e.className === "row " + kind);
  const seen = () => {
    while (waiting.length) waiting.shift()();
    const boxes = inside(get("sliders")).filter((e) => e.tag === "input").map((e) => String(e.type === "checkbox" ? e.checked : e.value));
    const list = inside(get("sliders")).find((e) => e.id === "place");
    const picked = inside(get("scales")).filter((e) => e.tag === "input").map((e) => e.checked);
    const equations = inside(get("equations")).filter((e) => e.className.startsWith("equation")).map((row) => {   // [letters, numbers, orange?] of each equation
      const stacks = inside(row).filter((e) => e.className.startsWith("stack"));
      return { letters: stacks.map((s) => s.children[0].textContent), numbers: stacks.map((s) => (s.className.includes(" up") ? "^" : "") + s.children[1].textContent), orange: stacks[0].className.includes("point") };
    });
    const order = get("sliders").children.map((e) => (e.id || e.className).split(" ").slice(0, 2).join(" ").trim());
    return { equations, order, disabled: get("reset").disabled, picture: { ...picture, title: get("title").textContent, story: get("story").textContent, axes: get("chart-description").textContent, boxes, place: list ? list.value || "" : "", ratio: picked } };
  };
  start(page, { react: (chart, data, layout) => { picture = JSON.parse(JSON.stringify({ data, layout })); }, purge() {} });
  return [seen(), ...steps.map(([what, value]) => {
    if (what === "back") get("reset").click();
    else if (what === "year") { const e = find("clock").children[1]; e.value = value; e.tell("input"); }
    else if (what === "play") find("clock").children[0].click();
    else if (what === "wait") for (let i = 0; i < value; i++) timers.forEach((act) => act && act());
    else if (what === "place") { const e = get("place"); e.value = value; e.tell("change"); }
    else if (what === "ratio") { const e = inside(get("scales")).find((x) => x.tag === "input"); e.checked = !e.checked; e.tell("change"); }
    else if (what === "decide") get("go").click();
    else { const e = get("s-" + what); if (e.type === "checkbox") { e.checked = !e.checked; e.tell("change"); } else { e.value = value; e.tell("input"); } }
    return seen();
  })];
});
process.stdout.write(JSON.stringify(answers));
