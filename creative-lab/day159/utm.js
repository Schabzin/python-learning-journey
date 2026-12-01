const REQUIRED = ["source", "medium", "campaign"];

function cleanTag(value) {
    return String(value || "")
        .trim()
        .toLowerCase()
        .replace(/\s+/g, "-");
}

function trackedLink(baseUrl, tags) {
    if (!baseUrl.startsWith("https://")) {
        throw new Error(`Link must start with https:// - got "${baseUrl}"`);
    }
    const url = new URL(baseUrl);
    for (const name of REQUIRED) {
        const value = cleanTag(tags[name]);
        if (value === "") {
            throw new Error(`Missing utm_${name}`);
        }
        url.searchParams.set(`utm_${name}`, value);
    }
    return url.toString();
}

module.exports = { cleanTag, trackedLink };

if (require.main === module) {
    const base = "https://example.com/december";
    console.log(trackedLink(base, { source: "Facebook", medium: "social", campaign: "December Braai" }));
    console.log(trackedLink(base, { source: "whatsapp", medium: "chat", campaign: "december-braai" }));

}