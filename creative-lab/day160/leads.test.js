const test = require("node:test");
const assert = require("node:assert");
const { leadsFrom, tallyLeads } = require("./leads.js");

test("same sender twice = one booking + one follow-up", () => {
    const messages = [
        { sender: "Thabo", text: "Book please (ref: facebook/social/x)" },
        { sender: "Thabo", text: "Can we bring a cooler box" },
    ];
    const result = leadsFrom(messages);
    assert.strictEqual(result.leads.length, 1)
    assert.strictEqual(result.followUps, 1);
});

test("a first message with no ref is tallied as 'no ref'", () => {
    const { leads } = leadsFrom([{ sender: "Mpho", text: "Hi, is there space Saturday?" }]);
    assert.deepStrictEqual(tallyLeads(leads, "source"), { "no ref": 1 });
});

test("an unknown field is refused", () => {
    assert.throws(() => tallyLeads([], "colour"));
});