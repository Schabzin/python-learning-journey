const fs = require("node:fs");
const REF = /\(ref: ([^]+)\)/;

function parseRef(message) {
    const match = message.match(REF);
    if (!match) {
        return null;
    }
    const [source, medium, campaign] = match[1].split("/");
    return { source, medium, campaign };
}

function tallyBy(messages, field) {
    const counts = {};
    let noRef = 0;
    for (const message of messages) {
        const ref = parseRef(message);
        if (ref === null) {
            noRef += 1;
            continue;
        }
        const key = ref[field] || "-";
        counts[key] = (counts[key] || 0) + 1;
    }
    return { counts, noRef };
}

module.exports = { parseRef, tallyBy };

if (require.main === module) {
    const messages = fs.readFileSync("leads.txt", "utf8")
        .split("\n")
        .filter(line => line.trim() !== "");
    const bySource = tallyBy(messages, "source");
    console.log(`${messages.length} messages`);
    for (const [source, count] of Object.entries(bySource.counts)) {
        console.log(`${source.padEnd(10)} ${count}`)
    }
    console.log(`${"no ref".padEnd(10)} ${bySource.noRef}`);
}