const chatMessages = document.getElementById("chatMessages");
const mensajeInput = document.getElementById("mensajeInput");
const btnEnviar = document.getElementById("btnEnviar");
const btnMicro = document.getElementById("btnMicro");
const btnLimpiar = document.getElementById("btnLimpiar");
const sugerencias = document.getElementById("sugerencias");

let escribiendo = false;
let grabando = false;
let detenidoPorUsuario = false;
let recognition = null;

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.lang = "es-ES";
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    recognition.onresult = (e) => {
        let texto = "";
        for (let i = e.resultIndex; i < e.results.length; i++) {
            texto += e.results[i][0].transcript;
        }
        mensajeInput.value = texto;
        mensajeInput.style.height = "auto";
        mensajeInput.style.height = Math.min(mensajeInput.scrollHeight, 120) + "px";
    };

    recognition.onend = () => {
        btnMicro.classList.remove("grabando");
        mensajeInput.placeholder = "Consulta sobre salud...";
        if (grabando && !detenidoPorUsuario) {
            const texto = mensajeInput.value.trim();
            if (texto) enviarMensaje();
        }
        grabando = false;
        detenidoPorUsuario = false;
    };

    recognition.onerror = (e) => {
        btnMicro.classList.remove("grabando");
        mensajeInput.placeholder = "Consulta sobre salud...";
        grabando = false;
        detenidoPorUsuario = false;
        if (e.error === "not-allowed") {
            agregarMensaje("Permiso de micrófono denegado. Concede acceso al micrófono en la configuración del navegador.", "bot");
        } else if (e.error === "no-speech") {
            agregarMensaje("No se detectó voz. Intenta de nuevo.", "bot");
        }
    };
}

function toggleMicro() {
    if (!recognition) {
        agregarMensaje("Tu navegador no soporta entrada por voz. Usa Chrome, Edge o Safari.", "bot");
        return;
    }
    if (grabando) {
        detenidoPorUsuario = true;
        recognition.stop();
        btnMicro.classList.remove("grabando");
        mensajeInput.placeholder = "Consulta sobre salud...";
        grabando = false;
    } else {
        mensajeInput.value = "";
        detenidoPorUsuario = false;
        try {
            recognition.start();
            btnMicro.classList.add("grabando");
            grabando = true;
            mensajeInput.placeholder = "Escuchando...";
        } catch (e) {
            agregarMensaje("Error al iniciar el micrófono: " + e.message, "bot");
        }
    }
}

function agregarMensaje(texto, tipo) {
    const div = document.createElement("div");
    div.className = `message ${tipo}`;
    div.innerHTML = `<div class="message-content"><p>${texto.replace(/\n/g, "</p><p>")}</p></div>`;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function mostrarEscribiendo() {
    const div = document.createElement("div");
    div.className = "writing-indicator";
    div.id = "writingIndicator";
    div.innerHTML = "<span></span><span></span><span></span>";
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function ocultarEscribiendo() {
    const el = document.getElementById("writingIndicator");
    if (el) el.remove();
}

async function enviarMensaje() {
    const mensaje = mensajeInput.value.trim();
    if (!mensaje || escribiendo) return;

    mensajeInput.value = "";
    mensajeInput.style.height = "auto";
    mensajeInput.placeholder = "Consulta sobre salud...";
    agregarMensaje(mensaje, "user");
    mostrarEscribiendo();
    escribiendo = true;
    btnEnviar.disabled = true;

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ mensaje })
        });
        const data = await response.json();
        ocultarEscribiendo();
        agregarMensaje(data.respuesta, "bot");
    } catch (error) {
        ocultarEscribiendo();
        agregarMensaje("Error de conexión. Verifica que el servidor esté funcionando.", "bot");
    }

    escribiendo = false;
    btnEnviar.disabled = false;
    mensajeInput.focus();
}

mensajeInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        enviarMensaje();
    }
});

mensajeInput.addEventListener("input", () => {
    mensajeInput.style.height = "auto";
    mensajeInput.style.height = Math.min(mensajeInput.scrollHeight, 120) + "px";
});

btnEnviar.addEventListener("click", enviarMensaje);
btnMicro.addEventListener("click", toggleMicro);

btnLimpiar.addEventListener("click", () => {
    chatMessages.innerHTML = "";
    agregarMensaje("¡Bienvenido a <strong>Saluda AI</strong>! ⚕️<br><br>Soy un asistente impulsado por <strong>Inteligencia Artificial</strong> con conocimiento en:<br>• 🏥 Primeros auxilios y emergencias<br>• 🩺 Enfermedades y síntomas comunes<br>• 🥗 Nutrición y alimentación saludable<br>• 🧠 Salud mental y bienestar<br><br>⚠️ <em>Información de referencia. No reemplaza una consulta médica profesional.</em>", "bot");
});

sugerencias.addEventListener("click", (e) => {
    const chip = e.target.closest(".chip");
    if (chip) {
        mensajeInput.value = chip.dataset.msg;
        enviarMensaje();
    }
});

mensajeInput.focus();
