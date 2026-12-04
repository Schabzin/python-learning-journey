function isLeap(year) {
    return (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
}

function daysInMonth(year, month) {
    const days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    if (month === 2 && isLeap(year)) return 29;
    return days[month - 1];
}

function toISO(ddmmyyyy) {
    const parts = ddmmyyyy.split("/");
    if (parts.length !== 3) throw new Error("Need dd/mm/yyyy: " + ddmmyyyy);
    const day = Number(parts[0]);
    const month = Number(parts[1]);
    const year = Number(parts[2]);
    if (month < 1 || month > 12) throw new Error("No month " + month);
    if (day < 1 || day > daysInMonth(year, month)) {
        throw new Error("No day " + day + " in month " + month + " of " + year);
    }
    return year + "-" + String(month).padStart(2, "0") + "-" + String(day).padStart(2, "0");
}

function toMinutes(hhmm) {
    const parts = hhmm.split(":");
    const h = Number(parts[0]);
    const m = Number(parts[1]);
    if (!(h >= 0 && h <= 23 && m >= 0 && m <= 59)) throw new Error("Not a time: " + hhmm);
    return h * 60 + m;
}

module.exports = { isLeap, daysInMonth, toISO, toMinutes };

if (require.main === module) {
    const raw = ["02/12/2026", "15/11/2026", "28/11/2026"];
    console.log("as text:", raw.slice().sort());
    console.log("as ISO: ", raw.map(toISO).sort());
    console.log("leap 2026, 2028, 1900, 2000:", isLeap(2026), isLeap(2028), isLeap(1900), isLeap(2000));
    console.log("'9:30' > '14:00' as text:", "9:30" > "14:00");
    console.log("9:30 vs 14:00 in minutes:", toMinutes("9:30"), toMinutes("14:00"));
    try {
        toISO("29/02/2026");
    } catch (e) {
        console.log("refused:", e.message);
    }
}