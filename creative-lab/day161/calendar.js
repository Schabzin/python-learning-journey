const { toISO } = require("../theory/dates.js");

function prepare(campaigns) {
    const ready = [];
    for (const c of campaigns) {
        const start = toISO(c.start);
        const end = toISO(c.end);
        if (end < start) {
            throw new Error(c.name + " ends before it starts");
        }
        ready.push({ name: c.name, start: start, end: end });
    }
    return ready;
}

function liveOn(ready, ddmmyyy) {
    const day = toISO(ddmmyyy);
    const names = [];
    for (const c of ready) {
        if (c.start <= day && day <= c.end) {
            names.push(c.name);
        }
    }
    return names;
}

function overlaps(ready) {
    const pairs = [];
    for (let i = 0; i < ready.length; i++) {
        for (let j = i + 1; j < ready.length; j++) {
            const a = ready[i];
            const b = ready[j];
            if (a.start <= b.end && b.start <= a.end) {
                pairs.push(a.name + " + " + b.name);
            }
        }
    }
    return pairs;
}

module.exports = { prepare, liveOn, overlaps };

if (require.main === module) {
    const ready = prepare([
        { name: "december-braai", start: "28/11/2026", end: "24/12/2026" },
        { name: "holiday-platters", start: "10/12/2026", end: "10/01/2027" },
        { name: "back-to-school", start: "11/01/2027", end: "31/01/2027" },
    ]);
    for (const day of ["02/12/2026", "15/12/2026", "31/12/2026", "15/01/2027", "05/02/2027"]) {
        const names = liveOn(ready, day);
        console.log(day, "->", names.length === 0 ? "NOTHING running" : names.join(", "));
    }
    console.log("overlaps:", overlaps(ready));
}