const fs = require("fs");
const { parseExport } = require("../day160/parse.js");
const { leadsFrom } = require("../day160/leads.js");
const { toISO } = require("../theory/dates.js");

function perDay(leads) {
    const counts = {};
    for (const lead of leads) {
        const day = toISO(lead.date);
        counts[day] = (counts[day] || 0) + 1;
    }
    return counts;
}

function dailyChart(counts) {
    const days = Object.keys(counts).sort();
    const lines = [];
    for (const day of days) {
        lines.push(day + " " + "#".repeat(counts[day]) + " " + counts[day]);
    }
    return lines;
}

module.exports = { perDay, dailyChart };

if (require.main === module) {
    const zone12 = fs.readFileSync(__dirname + "/../day160/export.txt", "utf8");
    const zone10 = fs.readFileSync(__dirname + "/export_branch2.txt", "utf8");
    const messages = parseExport(zone12).concat(parseExport(zone10));
    const { leads } = leadsFrom(messages);
    const counts = perDay(leads);
    console.log(leads.length + " bookings over " + Object.keys(counts).length + " days");
    console.log("as found:", Object.keys(counts).join(", "));
    for (const line of dailyChart(counts)) {
        console.log(line);
    }
}