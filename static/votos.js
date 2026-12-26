const socket = io();

socket.on("nuevo_voto", function(data) {
  const nombreId = data.candidato.replace(/ /g, "_");

  const votosEl = document.getElementById("votos-" + nombreId);
  if (votosEl) {
    votosEl.innerText = data.votos;
  }

  const animEl = document.getElementById("anim-" + nombreId);
  if (animEl) {
    animEl.style.display = "flex";
    setTimeout(() => animEl.style.display = "none", 2500);
  }

  reordenarConAnimacion();
});

function reordenarConAnimacion() {
  fetch("/votos")
    .then(r => r.json())
    .then(data => {
      const grid = document.getElementById("grid");
      const tarjetas = Array.from(grid.children);

      const posicionesAntes = {};
      tarjetas.forEach(t => {
        const rect = t.getBoundingClientRect();
        posicionesAntes[t.id] = { top: rect.top, left: rect.left };
      });

      grid.innerHTML = "";
      data.forEach((c, i) => {
        const nombreId = c.nombre.replace(/ /g, "_");
        const div = document.createElement("div");
        div.className = "candidate";
        div.id = "cand-" + nombreId;
        div.style.cssText = "--color: " + c.color;
        div.innerHTML = `
          <div class="posicion">${i + 1}</div>
          <img class="photo" src="/static/${c.imagen}" onerror="this.src='/static/avatar.png'">
          <div class="info">
            <div class="votes" id="votos-${nombreId}">${c.votos}</div>
            <div class="name">${c.nombre}</div>
          </div>
          <div class="last-vote" id="anim-${nombreId}" style="display:none">
            <img src="/static/avatar.png">
            +1 VOTO
          </div>
        `;
        grid.appendChild(div);
      });

      const tarjetasNuevas = Array.from(grid.children);
      tarjetasNuevas.forEach(t => {
        const antes = posicionesAntes[t.id];
        if (!antes) return;
        const despues = t.getBoundingClientRect();
        const dx = antes.left - despues.left;
        const dy = antes.top - despues.top;
        if (dx === 0 && dy === 0) return;
        t.style.transition = "none";
        t.style.transform = `translate(${dx}px, ${dy}px)`;
        requestAnimationFrame(() => {
          t.style.transition = "transform 0.6s ease";
          t.style.transform = "translate(0, 0)";
        });
      });
    });
}