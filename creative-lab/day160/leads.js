const fs = require("fs");
const { parseExport } = require("./parse.js");
const { parseRef } = require("../day159/report.js");

const FIELDS = ["source", "medium", "campaign"];

function leadsFrom(messages) {
    const seen = {};
    const leads = [];
    let followUps = 0;
    for (const msg of messages) {
        if (seen[msg.sender]) {
            followUps = followUps + 1;
            continue;
        }
        seen[msg.sender] = true;
        leads.push({ sender: msg.sender, date: msg.date, ref: parseRef(msg.text) });
    }
    return { leads, followUps };
}

function tallyLeads(leads, field) {
    if (!FIELDS.includes(field)) {
        throw new Error("Unknown field: " + field);
    }
    const counts = {};
    for (const lead of leads) {
        const label = lead.ref ? lead.ref[field] : "no ref";
        counts[label] = (counts[label] || 0) + 1;
    }
    return counts;
}

module.exports = { leadsFrom, tallyLeads };

if (require.main === module) {
    const text = fs.readFileSync(__dirname + "/export.txt", "utf8");
    const messages = parseExport(text);
    const { leads, followUps } = leadsFrom(messages);
    console.log(messages.length + " messages -> " + leads.length + " bookings (" + followUps + " follow-up)");
    console.log("by source:", tallyLeads(leads, "source"));
    console.log("by medium:", tallyLeads(leads, "medium"));
}