// Feed del Ad Library: consulta /api/ads con los filtros y maneja el gating por plan.
(function () {
  const grid = document.getElementById("ad-grid");
  const status = document.getElementById("ad-status");
  const moreBtn = document.getElementById("load-more");
  const form = document.getElementById("ad-filters");
  let page = 1;
  let loading = false;

  function params(p) {
    const q = new URLSearchParams();
    q.set("page", p);
    q.set("search", val("f-search"));
    q.set("searchin", val("f-searchin"));
    q.set("platform", val("f-platform"));
    q.set("niche", val("f-niche"));
    ["days_running", "adspend", "adscore", "store_traffic"].forEach((k) =>
      q.set(k, val("f-" + k) || "0"));
    q.set("scaling", document.getElementById("f-scaling").checked ? "1" : "0");
    return q.toString();
  }
  function val(id) { const el = document.getElementById(id); return el ? el.value : ""; }

  function showUpgrade(data) {
    document.getElementById("upgrade-headline").textContent =
      "¡Has alcanzado un filtro de pago!";
    document.getElementById("upgrade-text").textContent =
      data.message || "Mejora tu plan para usar este filtro.";
    document.getElementById("upgrade-modal").hidden = false;
  }

  function card(a) {
    const el = document.createElement("article");
    el.className = "ad-card";
    el.innerHTML = `
      <div class="ad-media" style="--hue:${a.media_hue}"><span>${a.platform}</span></div>
      <div class="ad-body">
        <div class="ad-head">
          <strong>${a.advertiser}</strong>
          ${a.scaling ? '<span class="tag">escalando</span>' : ""}
        </div>
        <p class="ad-text">${a.ad_text}</p>
        <div class="ad-meta">
          <span>${a.days_running}d</span>
          <span>adscore ${a.adscore}</span>
          <span>${Intl.NumberFormat().format(a.reach)} reach</span>
        </div>
        <a class="ad-store" href="/app/stores/${a.store_id}">${a.store_name} →</a>
        ${a.snapshot_url ? `<a class="ad-original" href="${a.snapshot_url}" target="_blank" rel="noopener noreferrer">Ver anuncio original →</a>` : ""}
      </div>`;
    return el;
  }

  async function load(reset) {
    if (loading) return;
    loading = true;
    if (reset) { page = 1; grid.innerHTML = ""; }
    status.textContent = "Cargando…";
    try {
      const res = await fetch("/api/ads?" + params(page));
      if (res.status === 403) {
        const data = await res.json();
        if (data.paywall) { window.location = "/login"; return; }
        if (data.upgrade) {
          showUpgrade(data);
          // revertir los filtros avanzados a su opción por defecto
          document.querySelectorAll("[data-adv]").forEach((el) => {
            if (el.type === "checkbox") el.checked = false; else el.selectedIndex = 0;
          });
          status.textContent = "";
          return;
        }
      }
      const data = await res.json();
      data.items.forEach((a) => grid.appendChild(card(a)));
      status.textContent = data.items.length || grid.children.length ? "" : "Sin resultados.";
      moreBtn.hidden = !data.has_more;
      page += 1;
    } catch (e) {
      status.textContent = "Error al cargar.";
    } finally {
      loading = false;
    }
  }

  form.addEventListener("change", () => load(true));
  form.addEventListener("submit", (e) => { e.preventDefault(); load(true); });
  document.getElementById("f-search").addEventListener("keyup", (e) => {
    if (e.key === "Enter") load(true);
  });
  moreBtn.addEventListener("click", () => load(false));
  load(true);
})();
