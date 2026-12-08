
document.addEventListener("DOMContentLoaded", () => {

    // =====================================
    // Mostrar y ocultar contraseñas
    // =====================================

    const botonesPassword = document.querySelectorAll(
        "[data-password-toggle]"
    );

    botonesPassword.forEach((boton) => {

        const campo = document.getElementById(
            boton.dataset.passwordToggle
        );

        if (!campo) {

            return;

        }

        boton.addEventListener("click", () => {

            const mostrar = campo.type === "password";

            campo.type = mostrar
                ? "text"
                : "password";

            boton.setAttribute(
                "aria-label",
                mostrar
                    ? "Ocultar contraseña"
                    : "Mostrar contraseña"
            );

            boton.setAttribute(
                "aria-pressed",
                String(mostrar)
            );

            const icono = document.createElement("i");

            icono.setAttribute(
                "data-lucide",
                mostrar ? "eye-off" : "eye"
            );

            boton.replaceChildren(icono);

            if (window.lucide) {

                window.lucide.createIcons();

            }

        });

    });


    // =====================================
    // Validación del registro
    // =====================================

    const formulario =
        document.getElementById("form-registro");

    if (!formulario) {

        return;

    }

    const contrasena =
        document.getElementById("contrasena");

    const confirmacion =
        document.getElementById("confirmacion");

    const mensajeError =
        document.getElementById("error-contrasena");


    function validarContrasenas() {

        const coinciden =
            contrasena.value === confirmacion.value;

        mensajeError.hidden =
            coinciden || confirmacion.value === "";

        confirmacion.setCustomValidity(

            coinciden
                ? ""
                : "Las contraseñas no coinciden."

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
