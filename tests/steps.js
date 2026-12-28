// Reads a list of {page, now}, and writes every step of the change: its words, its lines, and its layout. Then it presses the buttons of the first page.
const live = require("../src/pymacro101/web/live.js");
const { pages, jobs } = JSON.parse(require("fs").readFileSync(0, "utf8"));
const answers = jobs.map(({ page, now }) => {
  const p = pages[page], scene = new live.Scene(p.model, p.before, { ...p.state, now: { ...p.state.now, ...now } });
  return live.walk(p, scene).map((one) => ({ name: one.name, text: one.text, ...live.stepped(p, one) }));
});
process.stdout.write(JSON.stringify(answers));
