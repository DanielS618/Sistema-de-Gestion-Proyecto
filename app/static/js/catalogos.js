
document.addEventListener("DOMContentLoaded", () => {

    const formularios = document.querySelectorAll(
        "[data-formulario-filtros]"
    );

    formularios.forEach((formulario) => {

        const desde = formulario.querySelector(
            '[name="desde"]'
        );

        const hasta = formulario.querySelector(
            '[name="hasta"]'
        );

        const mensaje = formulario.querySelector(
            "[data-error-fechas]"
        );


        function validarFechas() {

            if (!desde || !hasta) {

                return true;

            }

            const valido = (

                !desde.value ||

                !hasta.value ||

                desde.value <= hasta.value

            );

            hasta.setCustomValidity(

                valido
                    ? ""
                    : "La fecha final debe ser igual o posterior a la inicial."

            );

            if (mensaje) {

                mensaje.hidden = valido;

            }

            return valido;

        }


        if (desde && hasta) {

            desde.addEventListener(
                "change",
                validarFechas
            );

            hasta.addEventListener(
                "change",
                validarFechas
            );

        }


        formulario.addEventListener(
            "submit",
            (evento) => {

                if (!validarFechas()) {

                    evento.preventDefault();

                    hasta.reportValidity();

                }

            }
        );


        // Actualizar resultados al cambiar un selector

        formulario.querySelectorAll("select")
            .forEach((selector) => {

                selector.addEventListener(
                    "change",
                    () => {

                        if (validarFechas()) {

                            formulario.requestSubmit();

                        }

                    }
                );

            });


        validarFechas();

    });

});
