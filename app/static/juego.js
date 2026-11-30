(() => {
  const AVATARES = [
    { id: "colibri", nombre: "Colibrí", emoji: "🐦" },
    { id: "tortuga", nombre: "Tortuga", emoji: "🐢" },
    { id: "delfin", nombre: "Delfín", emoji: "🐬" },
    { id: "jaguar", nombre: "Jaguar", emoji: "🐆" },
    { id: "buho", nombre: "Búho", emoji: "🦉" },
    { id: "rana", nombre: "Rana", emoji: "🐸" },
  ];

  const estado = {
    codigo: "",
    aliasSeleccionado: "",
    avatarSeleccionado: "",
    jugador: null,
    partida: null,
    primeraCarta: null,
    bloqueado: false,
    parejasEncontradas: 0,
    movimientos: 0,
    segundos: 0,
    temporizador: null,
  };

  const step1 = document.getElementById("step-1");
  const step2 = document.getElementById("step-2");
  const step3 = document.getElementById("step-3");

  const formCodigo = document.getElementById("form-codigo");
  const inputCodigo = document.getElementById("input-codigo");
  const btnCodigoDemo = document.getElementById("btn-codigo-demo");
  const bloqueAlias = document.getElementById("bloque-alias");
  const tituloClase = document.getElementById("titulo-clase");
  const listaAlias = document.getElementById("lista-alias");
  const listaAvatares = document.getElementById("lista-avatares");
  const btnIngresar = document.getElementById("btn-ingresar");
  const errorIngreso = document.getElementById("error-ingreso");

  const pasoIngreso = document.getElementById("paso-ingreso");
  const pasoActividades = document.getElementById("paso-actividades");
  const pasoTablero = document.getElementById("paso-tablero");
  const badgeJugador = document.getElementById("badge-jugador");
  const listaActividades = document.getElementById("lista-actividades-nino");

  const tituloPartida = document.getElementById("titulo-partida");
  const descripcionPartida = document.getElementById("descripcion-partida");
  const kpiParejas = document.getElementById("kpi-parejas");
  const kpiMovimientos = document.getElementById("kpi-movimientos");
  const kpiTiempo = document.getElementById("kpi-tiempo");
  const feedbackPartida = document.getElementById("feedback-partida");
  const tableroCartas = document.getElementById("tablero-cartas");
  const resumenPartida = document.getElementById("resumen-partida");
  const textoResumen = document.getElementById("texto-resumen");

  function actualizarStepper(pasoActivo) {
    const pasos = [step1, step2, step3];
    pasos.forEach((el, indice) => {
      const numero = indice + 1;
      el.classList.remove("activo", "completado");
      if (numero < pasoActivo) el.classList.add("completado");
      if (numero === pasoActivo) el.classList.add("activo");
    });
  }

  function mostrarErrorIngreso(mensaje) {
    errorIngreso.textContent = mensaje;
    errorIngreso.hidden = !mensaje;
  }

  function actualizarBotonIngreso() {
    const listo = Boolean(estado.aliasSeleccionado && estado.avatarSeleccionado);
    btnIngresar.disabled = !listo;
    if (listo) {
      btnIngresar.textContent = `¡Listo! Entrar como ${estado.aliasSeleccionado}`;
    } else if (estado.aliasSeleccionado) {
      btnIngresar.textContent = "Ahora elige tu avatar para continuar";
    } else {
      btnIngresar.textContent = "Elige tu alias y un avatar para continuar";
    }
  }

  function renderizarAvatares() {
    listaAvatares.replaceChildren();
    AVATARES.forEach((avatar) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "chip-opcion";
      if (estado.avatarSeleccionado === avatar.id) boton.classList.add("seleccionado");

      const icono = document.createElement("span");
      icono.className = "avatar-emoji";
      icono.textContent = avatar.emoji;
      const nombre = document.createElement("span");
      nombre.textContent = avatar.nombre;

      boton.append(icono, nombre);
      boton.addEventListener("click", () => {
        estado.avatarSeleccionado = avatar.id;
        renderizarAvatares();
        actualizarBotonIngreso();
      });
      listaAvatares.appendChild(boton);
    });
  }

  function renderizarAliases(ninos) {
    listaAlias.replaceChildren();
    ninos.forEach((nino) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "chip-opcion";
      if (estado.aliasSeleccionado === nino.alias) boton.classList.add("seleccionado");
      boton.textContent = nino.alias;
      boton.addEventListener("click", () => {
        estado.aliasSeleccionado = nino.alias;
        renderizarAliases(ninos);
        actualizarBotonIngreso();
      });
      listaAlias.appendChild(boton);
    });
  }

  async function buscarClase(codigoRaw) {
    mostrarErrorIngreso("");
    const codigo = codigoRaw.trim().toUpperCase();
    if (!codigo) return;

    const respuesta = await fetch(`/api/clases/${encodeURIComponent(codigo)}/ninos`);
    if (!respuesta.ok) {
      bloqueAlias.hidden = true;
      mostrarErrorIngreso("No encontramos ninguna clase con ese código. Prueba con CIE101.");
      return;
    }

    const datos = await respuesta.json();
    estado.codigo = datos.codigo;
    estado.aliasSeleccionado = "";
    estado.avatarSeleccionado = "";
    tituloClase.textContent = `✓ Clase encontrada: ${datos.nombre} (${datos.codigo})`;
    renderizarAliases(datos.ninos);
    renderizarAvatares();
    actualizarBotonIngreso();
    bloqueAlias.hidden = false;
  }

  formCodigo.addEventListener("submit", (evento) => {
    evento.preventDefault();
    buscarClase(inputCodigo.value);
  });

  btnCodigoDemo.addEventListener("click", () => {
    inputCodigo.value = "CIE101";
    buscarClase("CIE101");
  });

  btnIngresar.addEventListener("click", async () => {
    mostrarErrorIngreso("");
    const respuesta = await fetch("/api/ingreso", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        codigo: estado.codigo,
        alias: estado.aliasSeleccionado,
        avatar: estado.avatarSeleccionado,
      }),
    });

    if (!respuesta.ok) {
      mostrarErrorIngreso("Revisa el código, tu alias y el avatar elegido.");
      return;
    }

    estado.jugador = await respuesta.json();
    const avatarInfo = AVATARES.find((a) => a.id === estado.jugador.avatar);
    badgeJugador.textContent = `${avatarInfo ? avatarInfo.emoji : "⭐"} ${estado.jugador.alias} · ${estado.jugador.codigo}`;
    badgeJugador.hidden = false;

    pasoIngreso.hidden = true;
    await cargarActividades();
  });

  async function cargarActividades() {
    detenerTemporizador();
    actualizarStepper(2);
    pasoTablero.hidden = true;
    pasoActividades.hidden = false;

    const respuesta = await fetch("/api/actividades");
    const actividades = await respuesta.json();
    listaActividades.replaceChildren();

    if (!actividades.length) {
      const vacio = document.createElement("p");
      vacio.textContent = "Aún no hay actividades disponibles en este curso.";
      listaActividades.appendChild(vacio);
      return;
    }

    actividades.forEach((act) => {
      const tarjeta = document.createElement("article");
      tarjeta.className = "tarjeta-item";

      const info = document.createElement("div");
      const titulo = document.createElement("h3");
      titulo.textContent = `${act.orden}. ${act.titulo}`;
      const desc = document.createElement("p");
      desc.className = "ayuda-texto";
      desc.textContent = act.descripcion || `${act.preguntas.length} parejas para descubrir`;
      info.append(titulo, desc);

      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton boton-turquesa";
      boton.textContent = "Jugar esta actividad →";
      boton.addEventListener("click", () => iniciarPartida(act.id));

      tarjeta.append(info, boton);
      listaActividades.appendChild(tarjeta);
    });
  }

  function detenerTemporizador() {
    if (estado.temporizador) {
      clearInterval(estado.temporizador);
      estado.temporizador = null;
    }
  }

  function actualizarMarcador() {
    const total = estado.partida ? estado.partida.total_parejas : 0;
    kpiParejas.textContent = `${estado.parejasEncontradas} / ${total}`;
    kpiMovimientos.textContent = String(estado.movimientos);
    kpiTiempo.textContent = `${estado.segundos}s`;
  }

  function ponerDorso(boton) {
    boton.classList.remove("volteada", "error");
    boton.replaceChildren();
    const esPregunta = boton.dataset.tipo === "enunciado";
    const dorso = document.createElement("span");
    dorso.className = "carta-dorso";
    dorso.textContent = esPregunta ? "❓" : "💡";
    const etiqueta = document.createElement("span");
    etiqueta.className = "carta-etiqueta";
    etiqueta.textContent = esPregunta ? "Pregunta" : "Respuesta";
    boton.append(dorso, etiqueta);
  }

  function revelarCarta(boton) {
    boton.classList.add("volteada");
    boton.replaceChildren();
    const etiqueta = document.createElement("span");
    etiqueta.className = "carta-etiqueta";
    etiqueta.textContent = boton.dataset.tipo === "enunciado" ? "Pregunta" : "Respuesta";
    const texto = document.createElement("span");
    texto.className = "carta-texto";
    texto.textContent = boton.dataset.texto;
    boton.append(etiqueta, texto);
  }

  async function finalizarPartida() {
    detenerTemporizador();
    const total = estado.partida.total_parejas;
    feedbackPartida.className = "alerta alerta-ok";
    feedbackPartida.textContent = "¡Excelente trabajo! Encontraste todas las parejas.";

    await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nino_id: estado.jugador.nino_id,
        actividad_id: estado.partida.actividad_id,
        aciertos: total,
        total,
        duracion_segundos: estado.segundos,
      }),
    });

    textoResumen.textContent = `Completaste ${total} parejas en ${estado.segundos} segundos (${estado.movimientos} intentos). Tu resultado quedó guardado.`;
    resumenPartida.hidden = false;
  }

  async function manejarClickCarta(boton) {
    if (estado.bloqueado) return;
    if (boton.classList.contains("descubierta") || boton === estado.primeraCarta) return;

    revelarCarta(boton);

    if (!estado.primeraCarta) {
      estado.primeraCarta = boton;
      const busca = boton.dataset.tipo === "enunciado" ? "su respuesta correcta" : "su pregunta";
      feedbackPartida.className = "alerta";
      feedbackPartida.textContent = `Ahora busca ${busca}...`;
      return;
    }

    estado.movimientos += 1;
    const primera = estado.primeraCarta;
    estado.primeraCarta = null;

    if (primera.dataset.parejaId === boton.dataset.parejaId) {
      primera.classList.remove("volteada");
      boton.classList.remove("volteada");
      primera.classList.add("descubierta");
      boton.classList.add("descubierta");
      primera.disabled = true;
      boton.disabled = true;

      estado.parejasEncontradas += 1;
      actualizarMarcador();
      feedbackPartida.className = "alerta alerta-ok";
      feedbackPartida.textContent = "✓ ¡Muy bien! Encontraste una pareja correcta.";

      if (estado.parejasEncontradas === estado.partida.total_parejas) {
        await finalizarPartida();
      }
      return;
    }

    estado.bloqueado = true;
    primera.classList.add("error");
    boton.classList.add("error");
    actualizarMarcador();
    feedbackPartida.className = "alerta alerta-error";
    feedbackPartida.textContent = "✗ No forman pareja. Observa bien e inténtalo de nuevo.";

    setTimeout(() => {
      ponerDorso(primera);
      ponerDorso(boton);
      estado.bloqueado = false;
    }, 900);
  }

  async function iniciarPartida(actividadId) {
    detenerTemporizador();
    actualizarStepper(3);
    const respuesta = await fetch(`/api/actividades/${actividadId}/partida`);
    if (!respuesta.ok) return;

    estado.partida = await respuesta.json();
    estado.primeraCarta = null;
    estado.bloqueado = false;
    estado.parejasEncontradas = 0;
    estado.movimientos = 0;
    estado.segundos = 0;

    pasoActividades.hidden = true;
    pasoTablero.hidden = false;
    resumenPartida.hidden = true;

    tituloPartida.textContent = estado.partida.titulo;
    descripcionPartida.textContent = estado.partida.descripcion;
    feedbackPartida.className = "alerta";
    feedbackPartida.textContent = "Toca una carta morada (Pregunta) y busca su carta turquesa (Respuesta).";
    actualizarMarcador();

    tableroCartas.replaceChildren();
    estado.partida.cartas.forEach((carta) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "carta-memoria";
      if (carta.tipo === "respuesta") boton.classList.add("carta-respuesta");
      boton.dataset.idCarta = carta.id_carta;
      boton.dataset.parejaId = String(carta.pareja_id);
      boton.dataset.tipo = carta.tipo;
      boton.dataset.texto = carta.texto;
      ponerDorso(boton);
      boton.addEventListener("click", () => manejarClickCarta(boton));
      tableroCartas.appendChild(boton);
    });

    estado.temporizador = setInterval(() => {
      estado.segundos += 1;
      kpiTiempo.textContent = `${estado.segundos}s`;
    }, 1000);
  }

  document.getElementById("btn-cambiar-jugador").addEventListener("click", () => {
    detenerTemporizador();
    actualizarStepper(1);
    estado.jugador = null;
    badgeJugador.hidden = true;
    pasoActividades.hidden = true;
    pasoTablero.hidden = true;
    pasoIngreso.hidden = false;
  });

  document.getElementById("btn-volver-actividades").addEventListener("click", cargarActividades);
  document.getElementById("btn-elegir-otra").addEventListener("click", cargarActividades);
  document.getElementById("btn-rejugar").addEventListener("click", () => {
    if (estado.partida) iniciarPartida(estado.partida.actividad_id);
  });

  actualizarStepper(1);
})();
