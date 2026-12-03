const test = require("node:test");
const assert = require("node:assert");
const { fmtRand, costReport } = require("./cost.js");

test("cents become rands with 2 decimals", () => {
    assert.strictEqual(fmtRand(30000), "R300.00"); 
    assert.strictEqual(fmtRand(5), "R0.05");
});

test("money spent with no bookings says NOTHING back (no divide by 0)", () => {
    const lines = costReport({ radio: 20000 }, {});
    assert.deepStrictEqual(lines, ["radio: spent R200.00 - NOTHING back"]);
});

test("a source that booked but missing from spend is still reported", () => {
    const lines = costReport({}, { direct: 2 });
    assert.deepStrictEqual(lines, ["direct: 2 booking(s) - not in spend list"]);
});