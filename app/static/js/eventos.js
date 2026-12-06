document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("form[data-confirmar]").forEach((form) => {
        form.addEventListener("submit", (evento) => {
            if (!window.confirm(form.dataset.confirmar)) {
                evento.preventDefault();
            }
        });
    });

    const formulario = document.getElementById("form-evento");
    if (formulario) {
        const inicio = formulario.elements["fecha_inicio"];
        const fin = formulario.elements["fecha_fin"];

        const validarFechas = () => {
            fin.setCustomValidity("");
            if (inicio.value && fin.value && fin.value <= inicio.value) {
                fin.setCustomValidity("La fecha de fin debe ser posterior a la de inicio.");
            }
            if (inicio.value) {
                fin.min = inicio.value;
            }
        };

        inicio.addEventListener("change", validarFechas);
        fin.addEventListener("change", validarFechas);
        validarFechas();

        formulario.addEventListener("submit", (evento) => {
            validarFechas();
            if (!formulario.checkValidity()) {
                evento.preventDefault();
                formulario.reportValidity();
            }
        });
    }

    document.querySelectorAll(".alerta-exito").forEach((alerta) => {
        setTimeout(() => alerta.remove(), 5000);
    });
});