const api = {
  async getUrls(search = "", sort = "newest") {
    const params = new URLSearchParams({ search, sort });
    return request(`/api/urls?${params.toString()}`);
  },
  getUrl(code) {
    return request(`/api/urls/${encodeURIComponent(code)}`);
  },
  shorten(payload) {
    return request("/api/shorten", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  },
  deleteUrl(code) {
    return request(`/api/urls/${encodeURIComponent(code)}`, { method: "DELETE" });
  },
};

let clickChart;
let dashboardRefreshTimer;
let dashboardRequestInFlight = false;
let lastDashboardFetch = 0;
const DASHBOARD_REFRESH_INTERVAL = 5000;

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initHome();
  initDashboard();
  initQrPage();
});

async function request(url, options = {}) {
  const response = await fetch(url, options);
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) {
    const message = typeof data === "string" ? data : data.error || "Something went wrong.";
    throw new Error(message);
  }
  return data;
}

function initTheme() {
  const saved = localStorage.getItem("tinylink-theme");
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  setTheme(saved || (prefersDark ? "dark" : "light"));

  document.querySelectorAll(".theme-toggle").forEach((button) => {
    button.addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      setTheme(next);
    });
  });
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("tinylink-theme", theme);
  document.querySelectorAll(".theme-toggle").forEach((button) => {
    button.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
  });
  document.querySelectorAll(".theme-toggle i").forEach((icon) => {
    icon.className = theme === "dark" ? "fa-solid fa-sun" : "fa-solid fa-moon";
  });
  if (clickChart) {
    clickChart.options.scales.x.ticks.color = cssVar("--muted");
    clickChart.options.scales.y.ticks.color = cssVar("--muted");
    clickChart.options.scales.x.grid.color = chartGridColor();
    clickChart.options.scales.y.grid.color = chartGridColor();
    clickChart.options.plugins.legend.labels.color = cssVar("--text");
    clickChart.update();
  }
}

function initHome() {
  const form = document.querySelector("#shortenForm");
  const recentLinks = document.querySelector("#recentLinks");
  if (!form || !recentLinks) return;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = form.querySelector("button[type='submit']");
    submit.disabled = true;
    submit.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i>Shortening';

    try {
      const payload = Object.fromEntries(new FormData(form).entries());
      const data = await api.shorten(payload);
      showResult(data.url);
      showToast(data.created ? "Short URL created." : "Existing short URL reused.");
      form.reset();
      await loadHomeData();
    } catch (error) {
      showToast(error.message);
    } finally {
      submit.disabled = false;
      submit.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i>Shorten';
    }
  });

  loadHomeData();
}

async function loadHomeData() {
  try {
    const data = await api.getUrls();
    renderStats(data.stats);
    renderRecent(data.urls.slice(0, 5));
  } catch (error) {
    showToast(error.message);
  }
}

function showResult(url) {
  const card = document.querySelector("#resultCard");
  const text = document.querySelector("#shortUrlText");
  const copy = document.querySelector("#copyResult");
  const open = document.querySelector("#openResult");
  const qr = document.querySelector("#qrResult");
  if (!card) return;

  text.textContent = url.short_url;
  open.href = url.short_url;
  qr.href = `/qr/${encodeURIComponent(url.short_code)}`;
  copy.onclick = () => copyText(url.short_url);
  card.classList.remove("hidden");
}

function renderRecent(urls) {
  const container = document.querySelector("#recentLinks");
  if (!container) return;
  if (!urls.length) {
    container.innerHTML = '<div class="link-empty"><i class="fa-solid fa-link-slash"></i><span>No links yet. Shorten your first URL above!</span></div>';
    return;
  }

  container.innerHTML = urls.map((url) => `
    <article class="link-item">
      <strong>${escapeHtml(url.short_url)}</strong>
      <span class="muted">${escapeHtml(url.original_url)}</span>
      <span>${url.clicks} clicks &middot; ${formatDate(url.created_at)}</span>
    </article>
  `).join("");
}

function initDashboard() {
  const table = document.querySelector("#linksTable");
  if (!table) return;

  const search = document.querySelector("#searchInput");
  const sort = document.querySelector("#sortInput");
  const refresh = debounce(() => loadDashboard({ force: true }), 250);
  search.addEventListener("input", refresh);
  sort.addEventListener("change", () => loadDashboard({ force: true }));

  loadDashboard({ force: true });
  startDashboardAutoRefresh();
}

function startDashboardAutoRefresh() {
  if (dashboardRefreshTimer) return;

  dashboardRefreshTimer = window.setInterval(() => {
    if (document.visibilityState === "visible") {
      loadDashboard({ silent: true });
    }
  }, DASHBOARD_REFRESH_INTERVAL);

  window.addEventListener("focus", () => {
    refreshDashboardOnReturn();
  });

  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      refreshDashboardOnReturn();
    }
  });
}

function refreshDashboardOnReturn() {
  if (Date.now() - lastDashboardFetch > 1000) {
    loadDashboard({ force: true, silent: true });
  }
}

async function loadDashboard(options = {}) {
  const { force = false, silent = false } = options;
  const now = Date.now();
  if (dashboardRequestInFlight) return;
  if (!force && now - lastDashboardFetch < DASHBOARD_REFRESH_INTERVAL - 250) return;

  const search = document.querySelector("#searchInput")?.value || "";
  const sort = document.querySelector("#sortInput")?.value || "newest";
  dashboardRequestInFlight = true;
  try {
    const data = await api.getUrls(search, sort);
    lastDashboardFetch = Date.now();
    renderStats(data.stats);
    renderTable(data.urls);
    renderChart(data.chart);
  } catch (error) {
    if (!silent) {
      showToast(error.message);
    }
  } finally {
    dashboardRequestInFlight = false;
  }
}

function renderStats(stats) {
  Object.entries(stats).forEach(([key, value]) => {
    document.querySelectorAll(`[data-stat="${key}"]`).forEach((node) => {
      if (node.classList.contains("count-up")) {
        animateNumber(node, Number(value) || 0);
      } else {
        node.textContent = value === "None" ? "-" : value;
      }
    });
  });
}

function renderTable(urls) {
  const table = document.querySelector("#linksTable");
  if (!table) return;
  if (!urls.length) {
    table.innerHTML = '<tr><td class="table-empty" data-label="Links" colspan="5"><div class="table-empty-content"><i class="fa-solid fa-inbox"></i><span>No links found.</span></div></td></tr>';
    return;
  }

  table.innerHTML = urls.map((url) => `
    <tr>
      <td data-label="Short URL"><a class="text-link" href="${escapeAttr(url.short_url)}" target="_blank" rel="noopener">${escapeHtml(url.short_url)}</a></td>
      <td data-label="Original URL" class="url-cell">${escapeHtml(url.original_url)}</td>
      <td data-label="Clicks">${url.clicks}</td>
      <td data-label="Created">${formatDate(url.created_at)}</td>
      <td data-label="Actions">
        <div class="table-actions">
          <button class="small-button" title="Copy" aria-label="Copy" data-copy="${escapeAttr(url.short_url)}"><i class="fa-regular fa-copy"></i></button>
          <a class="small-button" title="QR" aria-label="QR" href="/qr/${encodeURIComponent(url.short_code)}"><i class="fa-solid fa-qrcode"></i></a>
          <button class="small-button danger" title="Delete" aria-label="Delete" data-delete="${escapeAttr(url.short_code)}"><i class="fa-regular fa-trash-can"></i></button>
        </div>
      </td>
    </tr>
  `).join("");

  table.querySelectorAll("[data-copy]").forEach((button) => {
    button.addEventListener("click", () => copyText(button.dataset.copy));
  });
  table.querySelectorAll("[data-delete]").forEach((button) => {
    button.addEventListener("click", async () => {
      const confirmed = window.confirm("Delete this short URL?");
      if (!confirmed) return;
      button.disabled = true;
      try {
        await api.deleteUrl(button.dataset.delete);
        showToast("Short URL deleted.");
        await loadDashboard({ force: true });
      } catch (error) {
        showToast(error.message);
        button.disabled = false;
      }
    });
  });
}

function renderChart(chartData) {
  const canvas = document.querySelector("#clickChart");
  if (!canvas || typeof Chart === "undefined") return;

  const config = {
    type: "line",
    data: {
      labels: chartData.labels,
      datasets: [{
        label: "Clicks",
        data: chartData.values,
        borderColor: cssVar("--primary"),
        backgroundColor: "rgba(99, 102, 241, 0.14)",
        fill: true,
        tension: 0.35,
        pointRadius: 3,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: cssVar("--text") } },
      },
      scales: {
        x: { ticks: { color: cssVar("--muted") }, grid: { color: chartGridColor() } },
        y: { beginAtZero: true, ticks: { color: cssVar("--muted"), precision: 0 }, grid: { color: chartGridColor() } },
      },
    },
  };

  if (clickChart) {
    clickChart.data = config.data;
    clickChart.options = config.options;
    clickChart.update();
  } else {
    clickChart = new Chart(canvas, config);
  }
}

async function initQrPage() {
  const image = document.querySelector("#qrImage");
  if (!image) return;

  const code = window.location.pathname.split("/").filter(Boolean).pop();
  image.src = `/api/qr/${encodeURIComponent(code)}`;
  document.querySelector("#qrTitle").textContent = code;
  document.querySelector("#downloadPng").href = `/api/qr/${encodeURIComponent(code)}?format=png&download=1`;
  document.querySelector("#downloadSvg").href = `/api/qr/${encodeURIComponent(code)}?format=svg&download=1`;

  let shortUrl = "";
  try {
    const data = await api.getUrl(code);
    shortUrl = data.url.short_url;
    document.querySelector("#qrShortUrl").textContent = shortUrl;
  } catch (error) {
    document.querySelector("#qrShortUrl").textContent = "Short URL not found.";
    showToast(error.message);
  }

  document.querySelector("#shareQr").addEventListener("click", async () => {
    if (!shortUrl) {
      showToast("Short URL is not available.");
      return;
    }
    try {
      if (navigator.share) {
        await navigator.share({ title: "TinyLink Pro QR", text: shortUrl, url: shortUrl });
      } else {
        copyText(shortUrl);
      }
    } catch (error) {
      if (error.name !== "AbortError") {
        showToast("Sharing failed.");
      }
    }
  });
}

function chartGridColor() {
  return document.documentElement.dataset.theme === "dark"
    ? "rgba(203, 213, 225, 0.16)"
    : "rgba(148, 163, 184, 0.16)";
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    showToast("Copied to clipboard.");
  } catch {
    showToast("Copy failed. Select and copy the URL manually.");
  }
}

function showToast(message) {
  const toast = document.querySelector("#toast");
  if (!toast) return;
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.remove("show"), 2600);
}

function animateNumber(node, target) {
  const start = Number(node.textContent) || 0;
  const duration = 650;
  const started = performance.now();
  const tick = (now) => {
    const progress = Math.min((now - started) / duration, 1);
    const value = Math.round(start + (target - start) * progress);
    node.textContent = value.toLocaleString();
    if (progress < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function debounce(callback, delay) {
  let timer;
  return (...args) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => callback(...args), delay);
  };
}

function formatDate(value) {
  if (!value) return "Never";
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(new Date(value));
}

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
  }[char]));
}

function escapeAttr(value) {
  return escapeHtml(value).replace(/`/g, "&#096;");
}
