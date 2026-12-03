const test = require("node:test");
const assert = require("node:assert");
const { parseExport } = require("./parse.js");

test("a line without a date stamp joins the message above", () => {
    const text = "02/12/2026, 10:02 - Lerato: Hi\nWe are 6\n(ref: whatsapp/chat/x)";
    const msgs = parseExport(text);
    assert.strictEqual(msgs.length, 1);
    assert.strictEqual(msgs[0].text, "Hi\nWe are 6\n(ref: whatsapp/chat/x)");
});

test("WhatsApp's own notice (no name) is skipped", () => {
    const text = "02/12/2026, 09:00 - Messages are encrypted.\n02/12/2026, 09:14 - Thabo: Hi";
    const msgs = parseExport(text);
    assert.strictEqual(msgs.length, 1);
    assert.strictEqual(msgs[0].sender, "Thabo")
});

test("Windows line endings (\\r\\n) are cleaned off", () => {
    const text = "02/12/2026, 09:14 - Thabo: Hi\r\n";
    const msgs = parseExport(text);
    assert.strictEqual(msgs[0].text, "Hi");
});