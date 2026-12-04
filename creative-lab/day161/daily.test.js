const test = require("node:test");
const assert = require("node:assert");
const { perDay, dailyChart } = require("./daily.js");

test("bookings from two branches on the same day add up", () => {
    const leads = [{ date: "03/12/2026" }, { date: "03/12/2026" }, { date: "28/11/2026" }];
    assert.deepStrictEqual(perDay(leads), { "2026-12-03": 2, "2026-11-28": 1 });
});

test("the chart lists days in date order, not in the order found", () => {
    const lines = dailyChart({ "2026-12-03": 2, "2026-11-28": 1 });
    assert.strictEqual(lines[0], "2026-11-28 # 1");
    assert.strictEqual(lines[1], "2026-12-03 ## 2");
});