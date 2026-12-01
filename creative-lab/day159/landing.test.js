const test = require("node:test");
const assert = require("node:assert");
const { readTags, refLine, whatsappLink } = require("./landing.js");

test("reads all three tags", () => {
    const tags = readTags("?utm_source=facebook&utm_medium=social&utm_campaign=december-braai");
    assert.deepStrictEqual(tags, { source: "facebook", medium: "social", campaign: "december-braai" });
});

test("no tags means direct", () => {
    assert.strictEqual(refLine(readTags("")), "ref: direct");
});

test("the ref travels inside the WhatsApp link", () => {
    const link = whatsappLink(readTags("?utm_source=facebook&utm_medium=social&utm_campaign=x"));
    assert.ok(link.includes("ref%3A%20facebook%2Fsocial%2Fx"));
});