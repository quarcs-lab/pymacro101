// Reads a list of {page, now, year}, and writes what the browser would draw for each one.
const { Scene, finish } = require("../src/pymacro101/web/live.js");
const jobs = JSON.parse(require("fs").readFileSync(0, "utf8"));
const answers = jobs.map(({ page, now, year }) => {
  const state = { ...page.state, now: { ...page.state.now, ...now }, year: year === null ? page.state.year : year };
  const scene = new Scene(page.model, page.before, state);
  const data = scene.resolve(page.data), layout = scene.resolve(page.layout);
  const legend = finish(data, layout, scene.resolve(page.legend || []));
  return { title: scene.resolve(page.title), story: scene.story(page.story), data, layout, legend, moves: scene.resolve(page.moves || []) };
});
process.stdout.write(JSON.stringify(answers));
