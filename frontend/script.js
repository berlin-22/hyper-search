const API_BASE = "http://127.0.0.1:8000";

// ---------- INIT ----------
document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("query");

  // Enter key to search
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") searchCourses();
  });

  // Load from URL params
  const params = new URLSearchParams(window.location.search);
  if (params.get("q")) {
    input.value = params.get("q");
    searchCourses();
  }
});

// ---------- SEARCH ----------
async function searchCourses() {
  const q = document.getElementById("query").value.trim();
  if (!q) return;

  // Update URL
  history.replaceState(null, "", `?q=${encodeURIComponent(q)}`);

  // Selected platforms
  const platforms = [...document.querySelectorAll(".filters input:checked")].map(
    (cb) => cb.value
  );
  const language = document.getElementById("language").value;
  const difficulty = document.getElementById("difficulty").value;

  // UI states
  clearAll();
  showLoader(true);
  hideMessages();

  try {
    const res = await fetch(
      `${API_BASE}/search?q=${encodeURIComponent(q)}&top_k=12`
    );

    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    showLoader(false);

    // Learning Path
    renderLearningPath(data.learning_path || []);

    // Platform results
    const ytCount = renderPlatform("youtube", data.youtube || [], platforms, language, difficulty);
    const udCount = renderPlatform("udemy", data.udemy || [], platforms, language, difficulty);
    const crCount = renderPlatform("coursera", data.coursera || [], platforms, language, difficulty);

    // Empty state
    if (ytCount + udCount + crCount === 0 && (!data.learning_path || !data.learning_path.length)) {
      document.getElementById("emptyBox").classList.add("active");
    }
  } catch (err) {
    showLoader(false);
    document.getElementById("errorBox").classList.add("active");
    console.error("Search failed:", err);
  }
}

// ---------- HELPERS ----------

function clearAll() {
  ["youtube", "udemy", "coursera"].forEach((id) => {
    document.getElementById(id).innerHTML = "";
    document.getElementById(id + "Section").classList.remove("active");
  });
  document.getElementById("learningPath").innerHTML = "";
  document.getElementById("pathSection").classList.remove("active");
}

function showLoader(show) {
  document.getElementById("loader").classList.toggle("active", show);
}

function hideMessages() {
  document.getElementById("errorBox").classList.remove("active");
  document.getElementById("emptyBox").classList.remove("active");
}

function renderLearningPath(steps) {
  if (!steps.length) return;

  const section = document.getElementById("pathSection");
  const box = document.getElementById("learningPath");
  section.classList.add("active");

  steps.forEach((s) => {
    box.innerHTML += `
      <div class="path-card">
        <div class="level">${escHtml(s.level)}</div>
        <div class="focus">${escHtml(s.focus)}</div>
        <div class="outcome">🎯 ${escHtml(s.outcome)}</div>
      </div>
    `;
  });
}

function renderPlatform(id, items, platforms, language, difficulty) {
  const section = document.getElementById(id + "Section");
  const box = document.getElementById(id);

  if (!platforms.includes(id) || !items.length) return 0;

  // Client-side filters
  const filtered = items.filter((i) => {
    if (language !== "all" && i.language && i.language !== language) return false;
    if (difficulty !== "all" && i.difficulty && i.difficulty !== difficulty) return false;
    return true;
  });

  if (!filtered.length) return 0;

  section.classList.add("active");

  filtered.forEach((i) => {
    const thumbHtml = i.thumbnail
      ? `<img class="thumb" src="${escAttr(i.thumbnail)}" alt="${escAttr(i.title)}" loading="lazy" />`
      : `<div class="thumb-placeholder">${platformEmoji(i.platform)}</div>`;

    const scorePercent = Math.min(100, Math.round((i.final_score || 0) * 100));

    box.innerHTML += `
      <div class="card">
        ${thumbHtml}
        <span class="score-badge">⚡ ${scorePercent}%</span>
        <div class="card-body">
          <h3>${escHtml(i.title)}</h3>
          <div class="badges">
            <span class="badge lang">${escHtml((i.language || "EN").toUpperCase())}</span>
            <span class="badge">${escHtml((i.difficulty || "all").toUpperCase())}</span>
            ${i.price ? `<span class="badge price">${escHtml(i.price.toUpperCase())}</span>` : ""}
          </div>
          <div class="card-footer">
            <a href="${escAttr(i.url)}" target="_blank" rel="noopener">Open →</a>
            <span class="platform-tag">${escHtml(i.platform)}</span>
          </div>
        </div>
      </div>
    `;
  });

  return filtered.length;
}

function platformEmoji(platform) {
  const map = { youtube: "📺", udemy: "🎓", coursera: "🏫" };
  return map[platform] || "📚";
}

function escHtml(str) {
  const d = document.createElement("div");
  d.textContent = str || "";
  return d.innerHTML;
}

function escAttr(str) {
  return (str || "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/'/g, "&#39;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
