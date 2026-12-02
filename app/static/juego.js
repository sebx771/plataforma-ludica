(() => {
  const zona = document.getElementById("zona-juego");
  if (!zona) return;

  const actividadId = Number(zona.dataset.actividadId);
  let cartas = [];
  let seleccionadas = [];
  let bloqueado = false;
  let parejasTotales = 0;
  let parejasDescubiertas = 0;
  let aciertosPrimerIntento = 0;
  const fallaronEnPartida = new Set();
  const inicioMs = Date.now();

  function mezclar(lista) {
    const copia = [...lista];
    for (let i = copia.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [copia[i], copia[j]] = [copia[j], copia[i]];
    }
    return copia;
  }

  function construirCartas(parejas) {
    const resultado = [];
    parejas.forEach((p, idx) => {
      resultado.push({
        uid: `e-${idx}-${p.pregunta_id}`,
        preguntaId: p.pregunta_id,
        tipo: "enunciado",
        texto: p.enunciado,
        descubierta: false,
      });
      resultado.push({
        uid: `r-${idx}-${p.pregunta_id}`,
        preguntaId: p.pregunta_id,
        tipo: "respuesta",
        texto: p.respuesta,
        descubierta: false,
      });
    });
    return mezclar(resultado);
  }

  function renderizarTablero(mensaje = "Voltea dos cartas para encontrar cada pareja.") {
    zona.innerHTML = "";

    const estado = document.createElement("p");
    estado.className = "subtitulo";
    estado.textContent = `Parejas descubiertas: ${parejasDescubiertas} de ${parejasTotales} · Aciertos al primer intento: ${aciertosPrimerIntento}`;
    zona.appendChild(estado);

    const aviso = document.createElement("p");
    aviso.id = "retroalimentacion";
    aviso.className = "retroalimentacion";
    aviso.textContent = mensaje;
    zona.appendChild(aviso);

    const rejilla = document.createElement("div");
    rejilla.className = "tablero-memoria";
    rejilla.style.display = "grid";
    rejilla.style.gridTemplateColumns = "repeat(auto-fit, minmax(150px, 1fr))";
    rejilla.style.gap = "12px";
    rejilla.style.marginTop = "14px";

    cartas.forEach((carta, pos) => {
      const estaVolteada =
        carta.descubierta || seleccionadas.some((idx) => idx === pos);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = carta.descubierta
        ? "boton boton-docente"
        : estaVolteada
          ? "boton boton-jugar"
          : "boton boton-tecnico";
      btn.style.minHeight = "88px";
      btn.style.padding = "10px";
      btn.textContent = estaVolteada ? carta.texto : "❓";
      btn.disabled = carta.descubierta || bloqueado;
      btn.addEventListener("click", () => alVoltearCarta(pos));
      rejilla.appendChild(btn);
    });

    zona.appendChild(rejilla);
  }

  async function registrarResultadoPareja(preguntaId, primerIntento) {
    await fetch("/api/memoria/resultado", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pregunta_id: preguntaId,
        primer_intento: primerIntento,
      }),
    });
  }

  async function alVoltearCarta(pos) {
    if (bloqueado) return;
    if (seleccionadas.includes(pos) || cartas[pos].descubierta) return;

    seleccionadas.push(pos);
    renderizarTablero();

    if (seleccionadas.length < 2) return;

    const [i1, i2] = seleccionadas;
    const c1 = cartas[i1];
    const c2 = cartas[i2];
    const esPareja =
      c1.preguntaId === c2.preguntaId && c1.tipo !== c2.tipo;

    if (esPareja) {
      c1.descubierta = true;
      c2.descubierta = true;
      parejasDescubiertas += 1;
      const sinFalloPrevio = !fallaronEnPartida.has(c1.preguntaId);
      if (sinFalloPrevio) {
        aciertosPrimerIntento += 1;
        await registrarResultadoPareja(c1.preguntaId, true);
      }
      seleccionadas = [];
      if (parejasDescubiertas >= parejasTotales) {
        await finalizarActividad();
      } else {
        renderizarTablero("¡Muy bien! Encontraste una pareja.");
      }
    } else {
      bloqueado = true;
      fallaronEnPartida.add(c1.preguntaId);
      fallaronEnPartida.add(c2.preguntaId);
      await registrarResultadoPareja(c1.preguntaId, false);
      if (c2.preguntaId !== c1.preguntaId) {
        await registrarResultadoPareja(c2.preguntaId, false);
      }
      renderizarTablero("No coinciden. ¡Intenta de nuevo!");
      setTimeout(() => {
        seleccionadas = [];
        bloqueado = false;
        renderizarTablero();
      }, 900);
    }
  }

  async function finalizarActividad() {
    const duracionSegundos = Math.max(0, Math.round((Date.now() - inicioMs) / 1000));
    const resp = await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos: aciertosPrimerIntento,
        total: parejasTotales,
        duracion_segundos: duracionSegundos,
      }),
    });
    const intento = await resp.json();
    zona.innerHTML = `
      <h2>¡Tablero completado!</h2>
      <p>Descubriste <strong>${intento.aciertos}</strong> de <strong>${intento.total}</strong> parejas al primer intento (${intento.porcentaje}%).</p>
      <a href="/juego" class="boton boton-jugar">Volver a actividades</a>
    `;
  }

  async function iniciar() {
    const resp = await fetch(`/api/actividades/${actividadId}/tablero`);
    if (!resp.ok) {
      zona.innerHTML = "<p>No se pudo cargar el tablero.</p>";
      return;
    }
    const datos = await resp.json();
    const parejas = datos.parejas || [];
    parejasTotales = parejas.length;
    cartas = construirCartas(parejas);
    renderizarTablero();
  }

  iniciar();
})();
