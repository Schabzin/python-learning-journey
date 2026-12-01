const test = require("node:test");
const assert = require("node:assert");
const { parseRef, tallyBy } = require("./report.js");

test("reads all three parts of a ref", () => {
    assert.deepStrictEqual(parseRef("Book (ref: facebook/social/x)"),
        { source: "facebook", medium: "social", campaign: "x"});
});

test("a message without a ref gives null", () => {
    assert.strictEqual(parseRef("Hi, how much is a plate"), null);
});

test("tally by source counts labels and no-ref separately", () => {
    const result = tallyBy(["(ref: facebook/a/b)", "(ref: facebook/a/b)", "hello", "(ref: direct)"], "source");
    assert.deepStrictEqual(result, { counts: { facebook: 2, direct: 1 }, noRef: 1 });

});