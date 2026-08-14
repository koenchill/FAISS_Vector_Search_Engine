const API_BASE = "/api";

const els = {
  query: document.getElementById("query"),
  category: document.getElementById("category"),
  minRating: document.getElementById("min-rating"),
  minYear: document.getElementById("min-year"),
  topK: document.getElementById("top-k"),
  indexName: document.getElementById("index-name"),
  button: document.getElementById("search-btn"),
  metrics: document.getElementById("metrics"),
  health: document.getElementById("health"),
  results: document.getElementById("results"),
};

function fillSelect(select, values, selected) {
  select.innerHTML = "";
  values.forEach((value) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value;
    if (value === selected) option.selected = true;
    select.appendChild(option);
  });
}

function renderRows(rows) {
  if (!rows.length) {
    els.results.innerHTML = "<tr><td colspan=\"6\">No matching documents.</td></tr>";
    return;
  }
  els.results.innerHTML = rows.map((row) => `
    <tr>
      <td>${row.Rank}</td>
      <td>${row["Similarity Score"]}</td>
      <td>${row.Category}</td>
      <td>${row.Rating}</td>
      <td>${row.Year}</td>
      <td>${row.Text}</td>
    </tr>
  `).join("");
}

async function loadMeta() {
  const [healthRes, metaRes] = await Promise.all([
    fetch(`${API_BASE}/health`),
    fetch(`${API_BASE}/meta`),
  ]);
  if (!healthRes.ok || !metaRes.ok) {
    throw new Error("API is not healthy");
  }
  const health = await healthRes.json();
  const meta = await metaRes.json();
  fillSelect(els.category, meta.categories, "All");
  fillSelect(els.indexName, meta.indexes, meta.default_index);
  els.health.textContent = `API healthy · ${health.indexed_vectors} vectors · ${health.dimensions}-d · indexes: ${health.indexes.join(", ")}`;
  els.health.className = "health ok";
}

async function runSearch() {
  const query = els.query.value.trim();
  if (!query) {
    els.metrics.textContent = "Enter a search query.";
    return;
  }

  els.button.disabled = true;
  els.metrics.textContent = "Searching…";
  try {
    const response = await fetch(`${API_BASE}/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        category: els.category.value,
        min_rating: Number(els.minRating.value),
        min_year: Number(els.minYear.value),
        top_k: Number(els.topK.value),
        index_name: els.indexName.value,
      }),
    });
    if (!response.ok) {
      const detail = await response.json().catch(() => ({}));
      throw new Error(detail.detail || `Search failed (${response.status})`);
    }
    const payload = await response.json();
    renderRows(payload.results);
    const qps = payload.latency_ms > 0 ? (1000 / payload.latency_ms).toFixed(1) : "n/a";
    els.metrics.textContent = `${payload.results_count} results · ${payload.latency_ms} ms · ${qps} QPS · index ${payload.index_name}`;
  } catch (error) {
    els.metrics.textContent = error.message;
    renderRows([]);
  } finally {
    els.button.disabled = false;
  }
}

els.button.addEventListener("click", runSearch);
els.query.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    runSearch();
  }
});

loadMeta().catch((error) => {
  els.health.textContent = `Cannot reach API at ${API_BASE}. ${error.message}`;
  els.health.className = "health err";
});
