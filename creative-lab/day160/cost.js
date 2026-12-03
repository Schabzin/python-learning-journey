const fs = require("fs");
const { parseExport } = require("./parse.js");
const { leadsFrom, tallyLeads } = require("./leads.js");

function fmtRand(cents) {
    return "R" + (cents / 100).toFixed(2);
}

function costReport(spend, counts) {
    const lines = [];
    for (const src in spend) {
        const cents = spend[src];
        const bookings = counts[src] || 0;
        if (cents === 0) {
            lines.push(src + ": free - " + bookings + " booking(s)");
        } else if (bookings === 0) {
            lines.push(src + ": spent " + fmtRand(cents) + " - NOTHING back");
        } else {
            const each = Math.round(cents / bookings);
            lines.push(src + ": " + fmtRand(each) + " per booking (" + bookings + " for " + fmtRand(cents) + ")");
        }
    }
    for (const src in counts) {
        if (!(src in spend)) {
            lines.push(src + ": " + counts[src] + " booking(s) - not in spend list");
        }
    }
    return lines;
}

module.exports = { fmtRand, costReport };

if (require.main === module) {
    const spend = JSON.parse(fs.readFileSync(__dirname + "/spend.json", "utf8"));
    const messages = parseExport(fs.readFileSync(__dirname + "/export.txt", "utf8"));
    const { leads } = leadsFrom(messages);
    const counts = tallyLeads(leads, "source");
    for (const line of costReport(spend, counts)) {
        console.log(line);
    }
}