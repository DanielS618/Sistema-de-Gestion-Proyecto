document.addEventListener("DOMContentLoaded", () => {

    const formulario = document.getElementById("form-registro");

    if (!formulario) {
        return;
    }

    const contrasena = document.getElementById("contrasena");

    const confirmacion = document.getElementById("confirmacion");

    const mensajeError = document.getElementById("error-contrasena");


    function validarContrasenas() {

        const coinciden =
            contrasena.value === confirmacion.value;

        mensajeError.hidden =
            coinciden || confirmacion.value === "";

        confirmacion.setCustomValidity(
            coinciden ? "" : "Las contraseñas no coinciden."
        );

        return coinciden;
    }


    contrasena.addEventListener(
        "input",
        validarContrasenas
    );

    confirmacion.addEventListener(
        "input",
        validarContrasenas
    );


    formulario.addEventListener("submit", (evento) => {

        if (!validarContrasenas()) {

            evento.preventDefault();

            mensajeError.hidden = false;

            confirmacion.reportValidity();
        }
    });

});