const test = require("node:test");

const assert = require("node:assert");
const { trackedLink } = require("./utm.js");

const BASE = "https://example.com/december";

test("capitals and spaces are cleaned", () => {
    const link = trackedLink(BASE, { source: "Facebook ", medium: "Social", campaign: "December Braai" });
    assert.ok(link.includes("utm_source=facebook"));
    assert.ok(link.includes("utm_campaign=december-braai"));
});

test("two links for one campaign differ only in source", () => {
    const fb = trackedLink(BASE, { source: "facebook", medium: "social", campaign: "december-braai" });
    const wa = trackedLink(BASE, { source: "whatsapp", medium: "social", campaign: "december-braai" });
    assert.strictEqual(fb.replace("facebook", "X"), wa.replace("whatsapp", "X"));
});

test("missing campaign is refused", () => {
    assert.throws(() => trackedLink(BASE, { source: "facebook", medium: "social" }), /utm_campaign/);
});

test("http (not https) is refused", () => {
    assert.throws(() => trackedLink("http://example.com", { source: "a", medium: "b", campaign: "c" }), /https/);
});

test("a source of only spaces is refused", () => {
    assert.throws(() => trackedLink(BASE, { source: "  ", medium: "social", campaign: "x" }), /utm_source/);
});