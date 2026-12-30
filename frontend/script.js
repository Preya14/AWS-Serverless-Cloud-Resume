const API_URL = "https://iloluy6807.execute-api.ap-south-1.amazonaws.com/count";

async function updateVisitorCount() {
    const countEl = document.getElementById("visitor-count");
    if (!countEl) return;

    try {
        const response = await fetch(API_URL, { method: "POST" });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        countEl.textContent = data.count;
    } catch (err) {
        console.error("Failed to fetch visitor count:", err);
        countEl.textContent = "—";
    }
}

updateVisitorCount();