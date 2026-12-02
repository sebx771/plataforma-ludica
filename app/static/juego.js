(() => {
  const zona = document.getElementById("zona-juego");
  if (!zona) return;

  const actividadId = Number(zona.dataset.actividadId);
  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  const inicioMs = Date.now();

  function mostrarPregunta() {
    if (indice >= preguntas.length) {
      finalizarActividad();
      return;
    }
    const pregunta = preguntas[indice];
    zona.innerHTML = "";

    const progreso = document.createElement("p");
    progreso.className = "subtitulo";
    progreso.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;
    zona.appendChild(progreso);

    const enunciado = document.createElement("h2");
    enunciado.textContent = pregunta.enunciado;
    zona.appendChild(enunciado);

    const contenedorOpciones = document.createElement("div");
    contenedorOpciones.className = "lista-opciones";

    const retro = document.createElement("p");
    retro.id = "retroalimentacion";
    retro.className = "retroalimentacion";

    pregunta.opciones.forEach((opcion) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton boton-jugar";
      boton.textContent = opcion;
      boton.addEventListener("click", async () => {
        const botones = contenedorOpciones.querySelectorAll("button");
        botones.forEach((b) => {
          b.disabled = true;
        });

        const resp = await fetch(`/api/actividades/${actividadId}/respuestas`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ pregunta_id: pregunta.id, respuesta: opcion }),
        });
        const datos = await resp.json();
        if (datos.correcta) {
          aciertos += 1;
          retro.textContent = "¡Muy bien!";
        } else {
          retro.textContent = `La respuesta correcta es: ${datos.respuesta_correcta}`;
        }

        const siguiente = document.createElement("button");
        siguiente.type = "button";
        siguiente.className = "boton boton-docente";
        siguiente.textContent = indice + 1 < preguntas.length ? "Siguiente →" : "Finalizar";
        siguiente.addEventListener("click", () => {
          indice += 1;
          mostrarPregunta();
        });
        zona.appendChild(siguiente);
      });
      contenedorOpciones.appendChild(boton);
    });

    zona.appendChild(contenedorOpciones);
    zona.appendChild(retro);
  }

  async function finalizarActividad() {
    const duracionSegundos = Math.max(0, Math.round((Date.now() - inicioMs) / 1000));
    const resp = await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos,
        total: preguntas.length,
        duracion_segundos: duracionSegundos,
      }),
    });
    const intento = await resp.json();
    zona.innerHTML = `
      <h2>¡Actividad completada!</h2>
      <p>Obtuviste <strong>${intento.aciertos}</strong> de <strong>${intento.total}</strong> aciertos (${intento.porcentaje}%).</p>
      <a href="/juego" class="boton boton-jugar">Volver a actividades</a>
    `;
  }

  async function iniciar() {
    const resp = await fetch(`/api/actividades/${actividadId}/jugar`);
    if (!resp.ok) {
      zona.innerHTML = "<p>No se pudo cargar la actividad.</p>";
      return;
    }
    const datos = await resp.json();
    preguntas = datos.preguntas || [];
    mostrarPregunta();
  }

  iniciar();
})();
