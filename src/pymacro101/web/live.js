/* The live graph: sliders, one model, and one picture that is drawn again after each move.
   Python describes the picture once, with small recipes in the place of numbers, such as "the value of y now".
   `resolve` turns each recipe into a number. The file _live.py has the same functions in Python, for print,
   and a test compares the two. No text of the student runs here: equations arrive as trees. */
"use strict";
(function () {
  const isRecipe = (x) => x !== null && typeof x === "object" && !Array.isArray(x) && "$" in x;
  const LEVELS = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8];

  function clean(x) {
    if (!Number.isFinite(x)) return NaN;
    const y = Number(x.toPrecision(12));
    return Math.abs(y) < 1e-14 ? 0 : y;
  }
  function show(x, places) {
    x = clean(x);
    if (Number.isNaN(x)) return "?";
    let s;
    if (places !== undefined || Math.abs(x) >= 1) {
      const [whole, part] = Math.abs(x).toFixed(places ?? 2).split(".");
      s = whole.replace(/\B(?=(\d{3})+$)/g, ",") + "." + part;
      if (places !== undefined) return (x < 0 ? "\u2212" : "") + s;
    } else s = Math.abs(x) < 1e-6 ? "0" : Number(Math.abs(x).toPrecision(3)).toFixed(9);
    if (s.includes(".")) s = s.replace(/0+$/, "").replace(/\.$/, "");
    return (x < 0 && s !== "0" ? "\u2212" : "") + s;
  }

  // One equation -----------------------------------------------------------------------------
  const CALLS = { sqrt: Math.sqrt, ln: Math.log, exp: Math.exp, min: Math.min, max: Math.max };
  function value(tree, v) {
    if (typeof tree === "number") return tree;
    if (typeof tree === "string") return v[tree];
    const [sign, a, b] = tree;
    if (sign === "call") return CALLS[a](...b.map((x) => value(x, v)));
    const x = value(a, v);
    if (sign === "neg") return -x;
    const y = value(b, v);
    switch (sign) {
      case "+": return x + y;
      case "-": return x - y;
      case "*": return x * y;
      case "/": return y === 0 ? NaN : x / y;
      default: return x === 0 && y < 0 ? NaN : Math.pow(x, y);
    }
  }

  // The model --------------------------------------------------------------------------------
  class Engine {
    constructor(model) { this.model = model; this.memory = new Map(); this.paths = new Map(); }
    run(numbers) {
      const key = JSON.stringify(numbers);
      if (this.memory.has(key)) return this.memory.get(key);
      const v = { ...numbers };
      for (const step of this.model.steps) {
        if ("set" in step) v[step.set] = value(step.to, v);
        else Object.assign(v, this.together(step, v));
      }
      if (this.memory.size > 5000) this.memory.clear();
      this.memory.set(key, v);
      return v;
    }
    together(step, known) {                       // Newton's method, from the answer that Python found
      const n = step.names.length;
      let guess = step.near.slice();
      const miss = (g) => {
        const v = { ...known };
        step.names.forEach((name, i) => { v[name] = g[i]; });
        return step.equal.map(([a, b]) => value(b, v) - value(a, v));
      };
      for (let turn = 0; turn < 60; turn++) {
        const error = miss(guess);
        if (Math.max(...error.map(Math.abs)) < 1e-12 * Math.max(1, ...guess.map(Math.abs))) break;
        const rows = error.map((e) => [...Array(n).fill(0), e]);
        for (let i = 0; i < n; i++) {
          const h = 1e-6 * Math.max(1, Math.abs(guess[i])), up = guess.slice(), down = guess.slice();
          up[i] += h; down[i] -= h;
          const a = miss(up), b = miss(down);
          rows.forEach((r, j) => { r[i] = (a[j] - b[j]) / (2 * h); });
        }
        for (let i = 0; i < n; i++) {             // solve the straight lines
          let best = i;
          for (let j = i + 1; j < n; j++) if (Math.abs(rows[j][i]) > Math.abs(rows[best][i])) best = j;
          [rows[i], rows[best]] = [rows[best], rows[i]];
          for (let j = 0; j < n; j++) {
            if (j === i) continue;
            const f = rows[j][i] / rows[i][i];
            for (let c = i; c <= n; c++) rows[j][c] -= f * rows[i][c];
          }
        }
        guess = guess.map((g, i) => g - rows[i][n] / rows[i][i]);
      }
      const good = Math.max(...miss(guess).map(Math.abs)) < 1e-8 * Math.max(1, ...guess.map(Math.abs));
      return Object.fromEntries(step.names.map((name, i) => [name, good ? guess[i] : NaN]));
    }
    path(numbers, years) {                        // year 0 is the economy before anything happens
      const key = JSON.stringify([numbers, years]);
      if (this.paths.has(key)) return this.paths.get(key);
      if (this.paths.size > 60) this.paths.clear();
      const now = { ...numbers }, found = [];
      const number = (x) => (typeof x === "string" ? numbers[x] : x);   // a shock can last "length" years
      for (let t = 0; t <= years; t++) {
        for (const [letter, p] of Object.entries(this.model.plan)) {
          if (p.letters) now[letter] = t >= 1 && t <= p.letters.length ? numbers[p.letters[t - 1]] : p.rest;   // a decision each year
          else if (p.years) now[letter] = t in p.years ? p.years[t] : p.rest;
          else now[letter] = t >= number(p.first) && t <= number(p.last) ? numbers[letter] : number(p.rest);
        }
        const v = this.run({ ...now });
        found.push(v);
        for (const [letter, [how, by]] of Object.entries(this.model.moves)) {
          now[letter] = how === "add" ? now[letter] + v[by] : v[by];
        }
      }
      this.paths.set(key, found);
      return found;
    }
  }

  // The recipes ------------------------------------------------------------------------------
  const TWO = {
    "+": (a, b) => a + b, "-": (a, b) => a - b, "*": (a, b) => a * b, "/": (a, b) => (b === 0 ? NaN : a / b),
    side: (a, b) => (a >= b ? 1 : -1), most: Math.max, least: Math.min, above: (a, b) => (a > b * (1 + 1e-9) ? 1 : 0),
  };
  const ONE = {
    max: (a) => Math.max(...a.filter(Number.isFinite)), min: (a) => Math.min(...a.filter(Number.isFinite)),
    sum: (a) => a.reduce((x, y) => x + y, 0), last: (a) => a[a.length - 1],
    round: (a) => (a < 0 ? -1 : 1) * Math.floor(Math.abs(a) + 0.5), log2: (a) => Math.log2(a), size: (a) => Math.abs(a), root: (a) => (a > 0 ? Math.sqrt(a) : 0),
    walk: (a) => { let s = 0; return a.map((x) => (s += x)); },
  };

  class Scene {
    constructor(model, before, state) {           // `before` has other equations, or it is the same model
      this.engine = new Engine(model); this.before = before ? new Engine(before) : this.engine; this.state = state;
    }
    moved(letters) {
      const { now, start } = this.state;
      return (letters === "any" ? Object.keys(now) : letters)
        .filter((i) => i === "equation" ? this.before !== this.engine : Math.abs(now[i] - start[i]) > 1e-9 * Math.max(1e-9, Math.abs(start[i])));
    }
    numbers(r) {
      const { now, start } = this.state;
      if (r.start === true) return { ...start };
      const mixed = { ...now };
      for (const i of r.start || []) if (i in start) mixed[i] = start[i];
      return mixed;
    }
    engineOf(r) { return r.start === true || (r.start || []).includes("equation") ? this.before : this.engine; }
    lookup(r, more) {
      const numbers = this.numbers(r), free = {};
      for (const [i, x] of Object.entries({ ...(r.at || {}), ...(more || {}) })) (i in numbers ? numbers : free)[i] = this.resolve(x);
      let v;
      if (r.year !== undefined) {
        const t = Math.max(0, Math.round(this.resolve(r.year)));
        v = this.engineOf(r).path(numbers, t)[t];
      } else v = this.engineOf(r).run(numbers);
      return Object.keys(free).length ? { ...v, ...free } : v;
    }
    resolve(r) {
      if (Array.isArray(r)) return r.map((x) => this.resolve(x));
      if (!isRecipe(r)) {
        if (r === null || typeof r !== "object") return r;
        return Object.fromEntries(Object.entries(r).map(([k, x]) => [k, this.resolve(x)]));
      }
      switch (r.$) {
        case "value": return clean(value(r.of, this.lookup(r)));
        case "sweep": {
          let xs = r.in;
          if (!xs) {
            const a = this.resolve(r.from), b = this.resolve(r.to), n = r.n, bend = a >= 0 && b >= 0 && !r.even;
            const f = bend ? Math.cbrt : (x) => x, g = bend ? (x) => x * x * x : (x) => x;
            xs = Array.from({ length: n + 1 }, (_, i) => g(f(a) + ((f(b) - f(a)) * i) / n));
          }
          return xs.map((x) => clean(value(r.of, this.lookup(r, { [r.x]: x }))));
        }
        case "years": {
          const all = this.engineOf(r).path(this.numbers(r), Math.round(this.resolve(r.n)));
          return all.slice(r.first || 0).map((v) => clean(value(r.of, v)));
        }
        case "clock": return this.state.year;
        case "table": return this.state.tables[r.of];
        case "pick": return this.resolve((isRecipe(r.from) ? this.resolve(r.from) : r.from)[Math.round(this.resolve(r.by))]);
        case "calc": {
          const a = this.resolve(r.a);
          if (!("b" in r)) return Array.isArray(a) && (r.do === "round" || r.do === "log2" || r.do === "size" || r.do === "root") ? a.map(ONE[r.do]) : ONE[r.do](a);
          const b = this.resolve(r.b), f = TWO[r.do];
          if (r.do === "where") return b[a.indexOf(ONE.max(a))]; // the place in b where the list a has its highest value
          if (Array.isArray(a)) return a.map((x, i) => f(x, Array.isArray(b) ? b[i] : b));
          return Array.isArray(b) ? b.map((y) => f(a, y)) : f(a, b);
        }
        case "level": {                           // an axis that stays, and grows in steps when it has to
          const need = this.resolve(r.for);
          for (let ten = 1; ten < 1e12; ten *= 10) for (const f of LEVELS) if (r.base * f * ten >= need) return r.base * f * ten;
          return r.base;
        }
        case "words": return r.parts.map((p) => (typeof p === "string" ? p : this.said(this.resolve(p)))).join("");
        case "labels": return this.resolve(r.of).map((x) => r.before + this.said(x) + r.after);
        case "digits": {
          const found = this.resolve(r.of);
          return Array.isArray(found) ? found.map((x) => show(x, r.places)) : show(found, r.places);
        }
        case "when": return this.resolve(this.moved(r.moved).length ? r.then : r.else);
        case "if": return this.resolve(this.resolve(r.test) > 0 ? r.then : r.else);
        case "name": return r.start ? this.state.startName : r.article ? this.state.the : this.state.name;
        default: throw new Error("unknown recipe " + r.$);
      }
    }
    said(x) { return typeof x === "number" ? show(x) : String(x); }

    // The sentence under the title -----------------------------------------------------------
    story(s) {
      const join = (a) => (a.length < 3 ? a.join(" and ") : a.slice(0, -1).join(", ") + ", and " + a[a.length - 1]);
      const changed = this.moved(s.inputs.map((i) => i.letter)), { now, start } = this.state;
      const said = [];
      const first = s.first ? this.resolve(s.first) : "";
      if (first) said.push(first);
      if (!changed.length) {
        if (s.still) said.push(this.resolve(s.still));
        return said.join(" ");
      }
      const inputs = s.inputs.filter((i) => changed.includes(i.letter));
      const outcomes = s.outcomes.map((o) => ({ words: o.words, plain: o.plain, many: o.many, now: this.resolve(o.now), start: this.resolve(o.start) }));
      const tell = (s.tell || []).map((t) => this.resolve(t));
      if (outcomes.some((o) => !Number.isFinite(o.now)) || tell.some((t) => t.includes("?"))) return [...said, "The model has no answer for these numbers. Move a slider back."].join(" ");
      const both = [...inputs.map((i) => [start[i.letter], now[i.letter]]), ...outcomes.map((o) => [o.start, o.now])];
      if (outcomes.length || tell.length) {
        if (outcomes.length && !tell.length && s.speak === "times" && both.every(([a, b]) => a > 0 && b > 0)) {
          const times = (a, b, words) => {
            const r = b / a, is = (x) => Math.abs(r - x) < 0.0005 * x;
            if (is(1)) return "the same " + words;
            if (is(0.5)) return "half the " + words;
            if (r < 0.995) return show(100 * r >= 1 ? Math.floor(100 * r + 0.5) : 100 * r) + " percent of the " + words;
            return (is(2) ? "twice" : show(r) + " times") + " the " + words;
          };
          const than = this.state.named ? " of " + this.state.startThe : "";
          said.push("With " + join(inputs.map((i) => times(start[i.letter], now[i.letter], i.words))) + ", " + this.state.the + " has "
            + join(outcomes.map((o) => times(o.start, o.now, o.words))) + than + (s.late || "") + ".");
        } else {
          const goes = (a, b, many) => (Math.abs(b - a) < 0.0005 * Math.max(1, Math.abs(a)) ? (show(a) !== show(b) ? "hardly change" + (many ? "" : "s") + " (" + show(b) + ", not " + show(a) + ")" : (many ? "stay at " : "stays at ") + show(b))
            : this.state.named ? (many ? "are " : "is ") + show(b) + " instead of " + show(a) : (b > a ? "rise" : "fall") + (many ? "" : "s") + " from " + show(a) + " to " + show(b));
          said.push("With " + join(inputs.map((i) => i.said ? i.said[now[i.letter]] : i.letter + " = " + show(now[i.letter]) + " instead of " + show(start[i.letter]))) + ", "
            + join(tell.length ? tell : outcomes.map((o) => o.plain + " " + goes(o.start, o.now, o.many))) + ".");
        }
      }
      for (const n of s.notes) if (this.moved(n.moved).length) said.push(this.resolve(n.text));
      return said.filter(Boolean).join(" ");
    }
    equation(html) {                              // the letters of the equation become the numbers of now
      const v = this.state.year === null ? this.engine.run(this.state.now) : this.engine.path(this.state.now, this.state.year)[this.state.year];
      const changed = this.moved("any");
      return html.replace(/\u27e6(!?)(.+?)\u27e7/g, (_, last, i) => {
        const s = show(v[i]);
        return "<b" + (changed.includes(i) ? ' class="moved ' + (this.kinds[i] || "") + '"' : "") + ">" + (s[0] === "\u2212" && !last ? "(" + s + ")" : s) + "</b>";
      });
    }
  }

  // A ratio scale: equal steps up are equal percentages.
  function ratio(layout, data) {
    const log = (y) => (y > 0 ? Math.log10(y) : -3);
    layout.yaxis = { ...layout.yaxis, type: "log", autorange: true, dtick: undefined };
    delete layout.yaxis.range;
    const all = data.filter((t) => t.visible !== false && (t.yaxis || "y") === "y").flatMap((t) => t.y).filter((y) => y > 0);
    if (Math.max(...all) > 5 * Math.min(...all)) {  // 1, 2, 5, 10, 20, 50 and so on, with their full names
      layout.yaxis.tickmode = "array";
      layout.yaxis.tickvals = [-3, -2, -1, 0, 1, 2, 3, 4, 5, 6].flatMap((p) => [1, 2, 5].map((f) => Number(f + "e" + p)));
      layout.yaxis.tickformat = ",.4~r";
    }
    for (const a of layout.annotations || []) if (a.yref === "y") a.y = log(a.y);
    return layout;
  }

  // The page ---------------------------------------------------------------------------------
  function start(page, P) {
    const byId = (id) => document.getElementById(id), chart = byId("chart");
    const first = page.state, state = { ...first, now: { ...first.now } };
    const scene = new Scene(page.model, page.before, state);
    scene.kinds = Object.fromEntries(page.sliders.map((c) => [c.letter, c.kind]));
    byId("source").textContent = page.source;
    const rows = [];
    let waiting = false, narrow = null, scales = null;
    if (page.ratio) {
      const row = make("label", { className: "scale" }, byId("scales"));
      scales = make("input", { type: "checkbox", checked: page.ratio === "on" }, row);
      row.append(" Ratio scale: equal steps up are equal percentages");
      scales.addEventListener("change", later);
    }

    function draw() {
      waiting = false;
      byId("title").textContent = scene.resolve(page.title);
      byId("story").textContent = scene.story(page.story);
      byId("equations").innerHTML = page.equations.map((e) => "<div>" + scene.equation(e) + "</div>").join("");
      const small = document.body.clientWidth < 560;
      const data = scene.resolve(page.data);
      const layout = scales && scales.checked ? ratio(scene.resolve(page.layout), data) : scene.resolve(page.layout);
      layout.autosize = true;
      layout.height = page.height;
      if (small) {
        layout.margin = { ...layout.margin, l: 48, r: Math.min(layout.margin.r, 78) };
        layout.font = { ...layout.font, size: 12 };
        for (const a of ["xaxis", "xaxis2"]) {    // a long title gets two lines
          const t = layout[a] && layout[a].title.text;
          if (!t || t.length < 38) continue;
          const cut = t.indexOf(" ", t.length / 2 - 4);
          layout[a].title.text = t.slice(0, cut) + "<br>" + t.slice(cut + 1);
          layout.margin.b += 16;
        }
        if (layout.xaxis2) {                      // two graphs side by side stand below each other on a phone
          layout.xaxis.domain = [0, 1]; layout.xaxis2.domain = [0, 1];
          layout.yaxis.domain = [0.58, 1]; layout.yaxis2.domain = [0, 0.42];
          layout.height = page.height * 1.6;
        }
      }
      chart.style.height = layout.height + "px";
      if (narrow !== null && narrow !== small) P.purge(chart);
      narrow = small;
      P.react(chart, data, layout, { responsive: true, displayModeBar: false, scrollZoom: false });
      for (const row of rows) row.update();
      const home = first.named ? first.now : first.start;
      byId("reset").disabled = state.year === first.year && Object.keys(home).every((i) => home[i] === state.now[i]);
      fit();
    }
    function later() { if (!waiting) { waiting = true; requestAnimationFrame(draw); } }
    function fit() {
      try { if (window.frameElement) window.frameElement.style.height = document.body.scrollHeight + 6 + "px"; } catch (e) { /* a page of another address */ }
    }
    function make(tag, more, parent) { const e = Object.assign(document.createElement(tag), more); parent.appendChild(e); return e; }

    for (const c of page.sliders) {
      const row = make("div", { className: "row " + (c.kind || "") }, byId("sliders"));
      if (c.switch) {                                                               // yes or no: a box to tick
        row.classList.add("switch");
        const tick = make("input", { type: "checkbox", id: "s-" + c.letter }, row), name = make("label", { htmlFor: "s-" + c.letter }, row);
        make("b", { textContent: c.letter }, name);
        if (c.words) make("span", { textContent: " " + c.words }, name);
        tick.addEventListener("change", () => { state.now[c.letter] = tick.checked ? 1 : 0; pick(); later(); });
        rows.push({ update() { tick.checked = state.now[c.letter] === 1; row.classList.toggle("moved", scene.moved([c.letter]).length > 0); } });
        continue;
      }
      const label = make("label", { htmlFor: "s-" + c.letter }, row);
      make("b", { textContent: c.letter }, label);
      if (c.words) make("span", { textContent: " " + c.words }, label);
      const range = make("input", { type: "range", id: "s-" + c.letter, min: 0, max: c.values.length - 1, step: 1 }, row);
      const box = make("input", { type: "text", inputMode: "decimal", className: "box" }, row);
      box.setAttribute("aria-label", (c.words || c.letter) + ", type a number");
      const near = (x) => c.values.reduce((best, v, i) => (Math.abs(v - x) < Math.abs(c.values[best] - x) ? i : best), 0);
      range.addEventListener("input", () => { state.now[c.letter] = c.values[+range.value]; pick(); later(); });
      box.addEventListener("change", () => {
        const x = Number(box.value.replace(/\u2212/g, "-").replace(/,/g, ""));
        if (Number.isFinite(x) && box.value.trim() && (!c.positive || x > 0)) state.now[c.letter] = Math.min(c.most ?? Infinity, Math.max(c.least ?? -Infinity, c.whole ? Math.round(x) : x));
        pick(); later();
      });
      rows.push({ update() {
        const x = state.now[c.letter];
        const seen = c.date ? String(x) : show(x);
        range.value = near(x); range.setAttribute("aria-valuetext", seen); box.value = seen;
        row.classList.toggle("moved", scene.moved([c.letter]).length > 0);
        row.classList.toggle("asleep", !!c.needs && state.now[c.needs] === 0);   // "years of the shock" waits for a shock
      } });
    }
    let list = null;
    function pick() { if (list && !page.places.stays) { list.value = ""; state.name = first.name; state.the = first.the; state.named = first.named; } }
    if (page.places) {
      const row = make("div", { className: "row place" }, byId("sliders"));
      make("label", { htmlFor: "place", textContent: page.places.label }, row);
      list = make("select", { id: "place" }, row);
      make("option", { value: "", textContent: "Choose" }, list);
      page.places.list.forEach((p, i) => make("option", { value: String(i), textContent: p.name }, list));
      list.addEventListener("change", () => {
        if (list.value === "") return;
        const p = page.places.list[+list.value];
        Object.assign(state.now, p.numbers); state.name = p.name; state.the = p.the; state.named = !page.places.stays; later();
      });
    }
    let timer = null;
    if (page.clock) {
      const row = make("div", { className: "row clock" }, byId("sliders"));
      const play = make("button", { type: "button", textContent: "\u25b6 Play" }, row);
      const range = make("input", { type: "range", min: page.clock.first || 0, max: page.clock.last, step: 1 }, row);
      const word = make("span", { className: "box" }, row);
      range.setAttribute("aria-label", page.clock.unit);
      const stop = () => { clearInterval(timer); timer = null; play.textContent = "\u25b6 Play"; };
      range.addEventListener("input", () => { stop(); state.year = +range.value; later(); });
      play.addEventListener("click", () => {
        if (timer) return stop();
        if (state.year >= page.clock.last) state.year = page.clock.first || 0;
        play.textContent = "\u275a\u275a Stop";
        timer = setInterval(() => { state.year += 1; if (state.year >= page.clock.last) { state.year = page.clock.last; stop(); } later(); }, page.clock.pace);
      });
      rows.push({ update() { range.value = state.year; word.textContent = page.clock.unit + " " + (state.year + (page.clock.zero || 0)); } });
    }
    if (page.game) {                                // one decision each year, and no way back
      const g = page.game, row = make("div", { className: "row game" }, byId("sliders"));
      const label = make("label", { htmlFor: "decision" }, row);
      make("b", { textContent: g.letter }, label);
      const word = make("span", {}, label);
      const range = make("input", { type: "range", id: "decision", min: 0, max: g.values.length - 1, step: 1 }, row);
      const box = make("input", { type: "text", inputMode: "decimal", className: "box" }, row);
      const go = make("button", { type: "button", id: "go" }, byId("sliders"));
      box.setAttribute("aria-label", g.words + ", type a number");
      const least = g.values[0], most = g.values[g.values.length - 1];
      const near = (x) => g.values.reduce((best, v, i) => (Math.abs(v - x) < Math.abs(g.values[best] - x) ? i : best), 0);
      const set = (x) => { state.now[g.letters[state.year]] = x; range.value = near(x); box.value = show(x); };
      const typed = () => {
        if (state.year >= g.letters.length) return;
        const x = Number(box.value.replace(/\u2212/g, "-").replace(/,/g, ""));
        set(box.value.trim() && Number.isFinite(x) ? Math.min(most, Math.max(least, x)) : state.now[g.letters[state.year]]);
      };
      range.addEventListener("input", () => set(g.values[+range.value]));
      box.addEventListener("change", typed);
      box.addEventListener("keydown", (e) => { if (e.key === "Enter") { typed(); go.click(); } });
      go.addEventListener("click", () => {
        const last = state.now[g.letters[state.year]];
        state.year += 1;
        if (state.year < g.letters.length) state.now[g.letters[state.year]] = last;   // the next year begins with the rate of this year
        later();
      });
      byId("reset").textContent = "Play again";
      rows.push({ update() {
        const over = state.year >= g.letters.length;
        row.hidden = go.hidden = over;
        if (over) return;
        word.textContent = " " + g.words;
        go.textContent = "Decide for year " + (state.year + 1);
        set(state.now[g.letters[state.year]]);
      } });
    }
    byId("reset").addEventListener("click", () => {
      Object.assign(state, first, { now: { ...(first.named ? first.now : first.start) } });
      if (list) list.value = "";
      later();
    });
    if (!page.sliders.length && !page.clock && !page.places && !page.game) byId("reset").hidden = true;
    draw();
    window.addEventListener("resize", later);
    window.addEventListener("load", fit);
  }

  function load(page) {                           // the drawing library, from one of two public addresses
    const [url, code, second] = page.library;
    const add = (src, integrity, next) => {
      const s = document.createElement("script");
      s.src = src; s.crossOrigin = "anonymous"; s.onload = () => start(page, window.Plotly); s.onerror = next;
      if (integrity) s.integrity = integrity;
      document.head.appendChild(s);
    };
    if (window.Plotly) return start(page, window.Plotly);
    add(url, code, () => add(second, null, () => {
      document.getElementById("reset").hidden = true;
      document.getElementById("story").textContent = "This graph needs the internet to start. Connect, and run the cell again. Without the internet, add .figure to the command: you get the same graph without sliders.";
    }));
  }

  const parts = { show, clean, value, ratio, Engine, Scene, load };
  if (typeof module === "object" && module.exports) module.exports = parts;
  else { window.pymacro101 = parts; load(JSON.parse(document.getElementById("page").textContent)); }
})();
