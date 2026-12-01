const WHATSAPP = "27732239762";
const TAGS = ["source", "medium", "campaign"];

function readTags(search) {
    const params = new URLSearchParams(search);
    const tags = {};
    for (const name of TAGS) {
        tags[name] = params.get(`utm_${name}`) || "";
    }
    return tags;
}

function refLine(tags) {
    if (!tags.source) {
        return "ref: direct";
    }
    return `ref: ${tags.source}/${tags.medium || "-"}/${tags.campaign || "-"}`;
}

function whatsappLink(tags) {
    const message = `Hi, I'd like to book for December braai.\n(${refLine(tags)})`;
    return `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(message)}`;
}

if (typeof module !== "undefined") {
    module.exports = { readTags, refLine, whatsappLink };
} else {
    const tags = readTags(window.location.search);
    document.getElementById("book").href = whatsappLink(tags);
    document.getElementById("ref").textContent = refLine(tags);
}