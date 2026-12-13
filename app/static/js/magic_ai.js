// Magic AI (demo): al subir una imagen, muestra una vista previa y marcas REALES
// del almacén que podrían vender un producto así. El matching por visión no es
// real (eso requeriría un modelo de imagen); aquí tiramos de las tiendas ya
// ingestadas y estimamos saturación. Etiquetado como demo en la interfaz.
(function () {
  const drop = document.getElementById("magic-drop");
  const file = document.getElementById("magic-file");
  const preview = document.getElementById("magic-preview");
  const result = document.getElementById("magic-result");
  const list = document.getElementById("magic-list");
  const status = document.getElementById("magic-status");

  const fmt = (n) => Intl.NumberFormat().format(n || 0);

  function showPreview(f) {
    if (!f) return;
    preview.src = URL.createObjectURL(f);
    preview.hidden = false;
  }

  async function analyze(f) {
    showPreview(f);
    result.hidden = false;
    status.textContent = "Analizando…";
    list.innerHTML = "";
    try {
      const res = await fetch("/api/magic");
      if (res.status === 403) { window.location = "/login"; return; }
      const data = await res.json();
      (data.items || []).forEach((b) => {
        const li = document.createElement("li");
        li.innerHTML =
          `<span class="logo" style="--hue:${b.logo_hue}">${(b.name || "?")[0]}</span>
           <span><a href="/app/stores/${b.store_id}">${b.name}</a>
             <small class="muted"> · ${b.niche}</small></span>
           <span class="muted">$${fmt(b.monthly_revenue)}/mes · saturación ${b.saturation}%</span>`;
        list.appendChild(li);
      });
      status.textContent = (data.items && data.items.length)
        ? "" : "Aún no hay tiendas en el almacén.";
    } catch (e) {
      status.textContent = "Error al analizar.";
    }
  }

  // Un único disparador para abrir el diálogo (clic en cualquier parte de la zona,
  // el botón incluido): evita el doble file.click() que bloqueaba Safari.
  drop.addEventListener("click", () => file.click());
  file.addEventListener("change", () => { if (file.files[0]) analyze(file.files[0]); });

  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    drop.classList.remove("over");
    const f = e.dataTransfer.files && e.dataTransfer.files[0];
    if (f) { file.files = e.dataTransfer.files; analyze(f); }
  });
})();
