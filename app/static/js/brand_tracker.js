// Botón seguir / dejar de seguir una marca. Maneja el límite por plan (upgrade).
(function () {
  const btn = document.getElementById("track-btn");
  if (!btn) return;

  function paint(tracked) {
    btn.dataset.tracked = tracked ? "1" : "0";
    btn.textContent = tracked ? "Siguiendo ✓" : "Seguir marca";
    btn.classList.toggle("btn-ghost", tracked);
    btn.classList.toggle("btn-primary", !tracked);
  }

  function showUpgrade(message) {
    document.getElementById("upgrade-headline").textContent = "Límite de marcas seguidas";
    document.getElementById("upgrade-text").textContent =
      message || "Mejora tu plan para seguir más marcas.";
    document.getElementById("upgrade-modal").hidden = false;
  }

  btn.addEventListener("click", async () => {
    const tracked = btn.dataset.tracked === "1";
    const action = tracked ? "unfollow" : "follow";
    btn.disabled = true;
    try {
      const res = await fetch(`/api/tracker/${btn.dataset.store}/${action}`, { method: "POST" });
      if (res.status === 403) {
        const data = await res.json();
        if (data.paywall) { window.location = "/login"; return; }
        if (data.upgrade) { showUpgrade(data.message); return; }
      }
      const data = await res.json();
      paint(data.tracked);
    } catch (e) {
      /* silencioso en la demo */
    } finally {
      btn.disabled = false;
    }
  });
})();
