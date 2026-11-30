(() => {
  const tabBtnActividades = document.getElementById("tab-btn-actividades");
  const tabBtnProgreso = document.getElementById("tab-btn-progreso");
  const panelActividades = document.getElementById("panel-actividades");
  const panelProgreso = document.getElementById("panel-progreso");
  const vistaLista = document.getElementById("vista-lista-docente");

  const listaActividades = document.getElementById("lista-actividades-docente");
  const formActividad = document.getElementById("form-actividad");
  const tituloForm = document.getElementById("titulo-form-actividad");
  const campoTitulo = document.getElementById("campo-titulo");
  const campoOrden = document.getElementById("campo-orden");
  const campoDescripcion = document.getElementById("campo-descripcion");
  const contenedorPreguntas = document.getElementById("contenedor-preguntas");
  const mensajeDocente = document.getElementById("mensaje-docente");
  const errorDocente = document.getElementById("error-docente");

  const selectNino = document.getElementById("select-nino");
  const tbodyIntentos = document.getElementById("tbody-intentos");
  const sinIntentos = document.getElementById("sin-intentos");

  let editandoId = null;

  function mostrarMensajes(ok, error) {
    mensajeDocente.textContent = ok || "";
    mensajeDocente.hidden = !ok;
    errorDocente.textContent = error || "";
    errorDocente.hidden = !error;
  }

  function renumerarPreguntas() {
    const tarjetas = contenedorPreguntas.querySelectorAll(".tarjeta-pregunta");
    const total = tarjetas.length;
    tarjetas.forEach((tarjeta, idx) => {
      const titulo = tarjeta.querySelector(".titulo-pregunta");
      if (titulo) titulo.textContent = `Pregunta ${idx + 1} de ${total}`;
    });
  }

  function actualizarOpcionesCorrectas(tarjetaPregunta) {
    const select = tarjetaPregunta.querySelector(".select-correcta");
    const valorPrevio = select.value;
    const opciones = Array.from(tarjetaPregunta.querySelectorAll(".input-opcion"))
      .map((input) => input.value.trim())
      .filter(Boolean);

    select.replaceChildren();
    opciones.forEach((texto) => {
      const option = document.createElement("option");
      option.value = texto;
      option.textContent = texto;
      select.appendChild(option);
    });
    if (opciones.includes(valorPrevio)) {
      select.value = valorPrevio;
    }
  }

  function crearTarjetaPregunta(datos = null) {
    const tarjeta = document.createElement("div");
    tarjeta.className = "tarjeta-pregunta";

    const cabecera = document.createElement("div");
    cabecera.className = "cabecera-seccion";
    const titulo = document.createElement("strong");
    titulo.className = "titulo-pregunta";
    const btnQuitar = document.createElement("button");
    btnQuitar.type = "button";
    btnQuitar.className = "boton boton-chico";
    btnQuitar.textContent = "Quitar";
    btnQuitar.addEventListener("click", () => {
      tarjeta.remove();
      renumerarPreguntas();
    });
    cabecera.append(titulo, btnQuitar);

    const inputEnunciado = document.createElement("input");
    inputEnunciado.type = "text";
    inputEnunciado.className = "input-enunciado";
    inputEnunciado.placeholder = "Escribe aquí la pregunta";
    inputEnunciado.required = true;
    inputEnunciado.value = datos ? datos.enunciado : "";

    const filaOpciones = document.createElement("div");
    filaOpciones.className = "fila-opciones";
    const opcionesIniciales = datos && datos.opciones.length ? datos.opciones : ["", "", ""];

    function agregarInputOpcion(valor = "") {
      if (filaOpciones.children.length >= 4) return;
      const input = document.createElement("input");
      input.type = "text";
      input.className = "input-opcion";
      input.placeholder = `Opción ${filaOpciones.children.length + 1}`;
      input.required = true;
      input.value = valor;
      input.addEventListener("input", () => actualizarOpcionesCorrectas(tarjeta));
      filaOpciones.appendChild(input);
    }

    opcionesIniciales.forEach((op) => agregarInputOpcion(op));

    const filaPie = document.createElement("div");
    filaPie.className = "cabecera-seccion";

    const labelCorrecta = document.createElement("label");
    labelCorrecta.textContent = "Respuesta correcta: ";
    const select = document.createElement("select");
    select.className = "select-correcta";
    labelCorrecta.appendChild(select);

    const btnMasOpcion = document.createElement("button");
    btnMasOpcion.type = "button";
    btnMasOpcion.className = "boton boton-chico";
    btnMasOpcion.textContent = "+ 4ta opción";
    btnMasOpcion.addEventListener("click", () => {
      agregarInputOpcion("");
      actualizarOpcionesCorrectas(tarjeta);
    });

    filaPie.append(labelCorrecta, btnMasOpcion);
    tarjeta.append(cabecera, inputEnunciado, filaOpciones, filaPie);
    actualizarOpcionesCorrectas(tarjeta);

    if (datos && datos.respuesta_correcta) {
      select.value = datos.respuesta_correcta;
    }

    return tarjeta;
  }

  function cerrarFormulario() {
    formActividad.hidden = true;
    vistaLista.hidden = false;
  }

  function abrirFormulario(actividad = null) {
    mostrarMensajes("", "");
    contenedorPreguntas.replaceChildren();

    if (actividad) {
      editandoId = actividad.id;
      tituloForm.textContent = `Editar actividad: ${actividad.titulo}`;
      campoTitulo.value = actividad.titulo;
      campoOrden.value = String(actividad.orden);
      campoDescripcion.value = actividad.descripcion || "";
      actividad.preguntas.forEach((p) => contenedorPreguntas.appendChild(crearTarjetaPregunta(p)));
    } else {
      editandoId = null;
      tituloForm.textContent = "Nueva actividad";
      campoTitulo.value = "";
      campoOrden.value = "1";
      campoDescripcion.value = "";
      for (let i = 0; i < 5; i += 1) {
        contenedorPreguntas.appendChild(crearTarjetaPregunta());
      }
    }

    renumerarPreguntas();
    vistaLista.hidden = true;
    formActividad.hidden = false;
  }

  async function cargarActividades() {
    const respuesta = await fetch("/api/actividades");
    const actividades = await respuesta.json();
    listaActividades.replaceChildren();

    if (!actividades.length) {
      const vacio = document.createElement("p");
      vacio.className = "ayuda-texto";
      vacio.textContent = "Aún no hay actividades. Haz clic en '+ Nueva actividad' para crear la primera.";
      listaActividades.appendChild(vacio);
      return;
    }

    actividades.forEach((act) => {
      const tarjeta = document.createElement("article");
      tarjeta.className = "tarjeta-item";

      const info = document.createElement("div");
      const titulo = document.createElement("h3");
      titulo.textContent = `${act.orden}. ${act.titulo}`;
      const detalle = document.createElement("p");
      detalle.className = "ayuda-texto";
      detalle.textContent = `${act.preguntas.length} preguntas · ${act.descripcion || "Sin descripción"}`;
      info.append(titulo, detalle);

      const acciones = document.createElement("div");
      acciones.className = "acciones-fila";

      const btnEditar = document.createElement("button");
      btnEditar.type = "button";
      btnEditar.className = "boton boton-chico";
      btnEditar.textContent = "Editar";
      btnEditar.addEventListener("click", () => abrirFormulario(act));

      const btnEliminar = document.createElement("button");
      btnEliminar.type = "button";
      btnEliminar.className = "boton boton-peligro boton-chico";
      btnEliminar.textContent = "Eliminar";
      btnEliminar.addEventListener("click", async () => {
        if (!window.confirm(`¿Eliminar la actividad "${act.titulo}"?`)) return;
        const del = await fetch(`/api/actividades/${act.id}`, { method: "DELETE" });
        if (del.ok) {
          mostrarMensajes("Actividad eliminada.", "");
          await cargarActividades();
        }
      });

      acciones.append(btnEditar, btnEliminar);
      tarjeta.append(info, acciones);
      listaActividades.appendChild(tarjeta);
    });
  }

  formActividad.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    mostrarMensajes("", "");

    const preguntas = Array.from(contenedorPreguntas.querySelectorAll(".tarjeta-pregunta")).map(
      (tarjeta) => {
        const enunciado = tarjeta.querySelector(".input-enunciado").value.trim();
        const opciones = Array.from(tarjeta.querySelectorAll(".input-opcion"))
          .map((input) => input.value.trim())
          .filter(Boolean);
        const respuesta_correcta = tarjeta.querySelector(".select-correcta").value;
        return { enunciado, opciones, respuesta_correcta };
      }
    );

    const payload = {
      titulo: campoTitulo.value.trim(),
      descripcion: campoDescripcion.value.trim(),
      orden: Number(campoOrden.value),
      preguntas,
    };

    const url = editandoId ? `/api/actividades/${editandoId}` : "/api/actividades";
    const method = editandoId ? "PUT" : "POST";

    const respuesta = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!respuesta.ok) {
      const error = await respuesta.json();
      const detalle = Array.isArray(error.detail)
        ? error.detail.map((item) => item.msg).join(" | ")
        : error.detail || "No se pudo guardar la actividad.";
      mostrarMensajes("", `No se guardó: ${detalle}`);
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }

    cerrarFormulario();
    mostrarMensajes("Actividad guardada correctamente.", "");
    await cargarActividades();
  });

  async function cargarNinos() {
    const respuesta = await fetch("/api/ninos");
    const ninos = await respuesta.json();
    selectNino.replaceChildren();
    ninos.forEach((nino) => {
      const option = document.createElement("option");
      option.value = String(nino.id);
      option.textContent = `${nino.alias} (${nino.avatar})`;
      selectNino.appendChild(option);
    });
    if (ninos.length) {
      await cargarProgreso(ninos[0].id);
    }
  }

  async function cargarProgreso(ninoId) {
    const respuesta = await fetch(`/api/ninos/${ninoId}/progreso`);
    if (!respuesta.ok) return;
    const datos = await respuesta.json();

    document.getElementById("prog-porcentaje").textContent = `${datos.porcentaje_aciertos}%`;
    document.getElementById("prog-completadas").textContent = String(datos.actividades_completadas);
    document.getElementById("prog-tiempo").textContent = `${datos.tiempo_juego_segundos}s`;
    document.getElementById("prog-intentos").textContent = String(datos.total_intentos);

    tbodyIntentos.replaceChildren();
    sinIntentos.hidden = datos.intentos.length > 0;

    datos.intentos.forEach((intento) => {
      const fila = document.createElement("tr");
      const fechaTexto = new Date(intento.fecha).toLocaleString("es-CO");
      [
        intento.actividad_titulo,
        `${intento.aciertos} / ${intento.total}`,
        `${intento.duracion_segundos}s`,
        fechaTexto,
      ].forEach((valor) => {
        const celda = document.createElement("td");
        celda.textContent = valor;
        fila.appendChild(celda);
      });
      tbodyIntentos.appendChild(fila);
    });
  }

  tabBtnActividades.addEventListener("click", () => {
    tabBtnActividades.classList.add("activa");
    tabBtnProgreso.classList.remove("activa");
    panelActividades.hidden = false;
    panelProgreso.hidden = true;
  });

  tabBtnProgreso.addEventListener("click", async () => {
    tabBtnProgreso.classList.add("activa");
    tabBtnActividades.classList.remove("activa");
    panelActividades.hidden = true;
    panelProgreso.hidden = false;
    await cargarNinos();
  });

  selectNino.addEventListener("change", () => {
    if (selectNino.value) cargarProgreso(selectNino.value);
  });

  document.getElementById("btn-nueva-actividad").addEventListener("click", () => abrirFormulario());
  document.getElementById("btn-cancelar-form").addEventListener("click", cerrarFormulario);
  document.getElementById("btn-cancelar-form-abajo").addEventListener("click", cerrarFormulario);
  document.getElementById("btn-agregar-pregunta").addEventListener("click", () => {
    contenedorPreguntas.appendChild(crearTarjetaPregunta());
    renumerarPreguntas();
  });

  cargarActividades();
})();
