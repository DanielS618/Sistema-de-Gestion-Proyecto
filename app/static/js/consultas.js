document.addEventListener("DOMContentLoaded", () => {

    const formulario =
        document.getElementById("form-consultas");

    if (!formulario) {
        return;
    }

    const desde = document.getElementById("desde");
    const hasta = document.getElementById("hasta");

    const disponibilidad =
        document.getElementById("disponibilidad");

    const orden = document.getElementById("orden");

    const mensajeError =
        document.getElementById("error-fechas");


    function validarFechas() {

        const valido = !desde.value
            || !hasta.value
            || desde.value <= hasta.value;

        mensajeError.hidden = valido;

        hasta.setCustomValidity(
            valido
                ? ""
                : "La fecha final debe ser igual o posterior a la inicial."
        );

        return valido;
    }


    desde.addEventListener("change", validarFechas);

    hasta.addEventListener("change", validarFechas);


    formulario.addEventListener("submit", (evento) => {

        if (!validarFechas()) {

            evento.preventDefault();

            hasta.reportValidity();
        }

    });


    disponibilidad.addEventListener("change", () => {

        if (validarFechas()) {
            formulario.requestSubmit();
        }

    });


    orden.addEventListener("change", () => {

        if (validarFechas()) {
            formulario.requestSubmit();
        }

    });

});