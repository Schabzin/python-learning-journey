const fs = require("fs");
const START = /^(\d{2}\/\d{2}\/\d{4}), (\d{2}:\d{2}) - /;

function parseExport(text) {
    const lines = text.split("\n");
    const messages = [];

    for (const raw of lines) {
        const line = raw.trimEnd();
        if (line === "") continue;

        const m = line.match(START);
        if (m) {
            const rest = line.slice(m[0].length);
            const colon = rest.indexOf(": ");
            if (colon === -1) continue;
            messages.push({
                date: m[1],
                time: m[2],
                sender: rest.slice(0, colon),
                text: rest.slice(colon + 2),
            });
        } else if (messages.length > 0) {
            const last = messages[messages.length - 1];
            last.text = last.text + "\n" + line;
        }
    }
    return messages;
}

module.exports = { parseExport, START };

if (require.main === module) {
    const text = fs.readFileSync(__dirname + "/export.txt", "utf8");
    const messages = parseExport(text);
    console.log(messages.length + " messages");
    for (const msg of messages) {
        console.log("---", msg.date, msg.time, msg.sender);
        console.log(msg.text);
    }
}