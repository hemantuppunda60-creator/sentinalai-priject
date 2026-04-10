chrome.downloads.onChanged.addListener(async (delta) => {
    if (!delta.state || delta.state.current !== "complete") return;

    chrome.downloads.search({ id: delta.id }, async (items) => {
        if (!items || !items.length) return;

        const item = items[0];

        const payload = {
            download_id: item.id,
            filename: item.filename || "",
            final_url: item.finalUrl || "",
            mime: item.mime || "",
            file_size: item.fileSize || 0,
            source_url: item.url || ""
        };

        try {
            await fetch("http://127.0.0.1:8000/api/analyze-download-metadata", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });
        } catch (e) {
            console.error("SentinelAI metadata send failed", e);
        }
    });
});