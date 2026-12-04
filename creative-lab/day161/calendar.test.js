const test = require("node:test");
const assert = require("node:assert");
const { prepare, liveOn, overlaps } = require("./calendar.js");

test("a campaign that ends before it starts is refused", () => {
    assert.throws(() => prepare([{ name: "oops", start: "10/12/2026", end: "01/12/2026" }]));
});

test("the first and last day of a campaign both count as live", () => {
    const ready = prepare([{ name: "braai", start: "28/11/2026", end: "24/12/2026" }]);
    assert.deepStrictEqual(liveOn(ready, "28/11/2026"), ["braai"]);
    assert.deepStrictEqual(liveOn(ready, "24/12/2026"), ["braai"]);
});

test("back-to-back campaigns (one ends, next starts the day after) do not overlap", () => {
    const ready = prepare([
        { name: "platters", start: "10/12/2026", end: "10/01/2027" },
        { name: "school", start: "11/01/2027", end: "31/01/2027" },
    ]);
    assert.deepStrictEqual(overlaps(ready), []);
});