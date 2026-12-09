
document.addEventListener("DOMContentLoaded", () => {

    const elemento = document.getElementById("datos-reportes");

    if (!elemento) {
        return;
    }

    if (!window.Chart) {

        document.querySelectorAll(".reporte-chart")
            .forEach(contenedor => {

                contenedor.textContent =
                    "No fue posible cargar el gráfico.";

                contenedor.classList.add("reporte-sin-datos");

            });

        document.querySelectorAll(".reporte-dona canvas")
            .forEach(canvas => {
                canvas.hidden = true;
            });

        return;

    }

    const datos = JSON.parse(elemento.textContent);

    Chart.defaults.font.family = "Inter, sans-serif";
    Chart.defaults.color = "#64748b";


    // =====================================
    // INSCRIPCIONES POR EVENTO
    // =====================================

    const canvasInscripciones =
        document.getElementById("reporte-inscripciones");

    if (canvasInscripciones) {

        new Chart(canvasInscripciones, {

            type: "bar",

            data: {

                labels: datos.inscripciones.etiquetas,

                datasets: [

                    {
                        label: "Inscripciones activas",
                        data: datos.inscripciones.inscritos,
                        backgroundColor: "#2563eb",
                        borderRadius: 6
                    },

                    {
                        label: "Capacidad",
                        data: datos.inscripciones.capacidad,
                        backgroundColor: "#bfdbfe",
                        borderRadius: 6
                    }

                ]

            },

            options: {

                responsive: true,
                maintainAspectRatio: false,

                plugins: {

                    legend: {

                        position: "bottom",

                        labels: {
                            usePointStyle: true,
                            padding: 20
                        }

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        ticks: {
                            precision: 0
                        },

                        grid: {
                            color: "#e2e8f0"
                        }

                    },

                    x: {

                        grid: {
                            display: false
                        },

                        ticks: {

                            callback: function (valor) {

                                const texto =
                                    this.getLabelForValue(valor);

                                return texto.length > 18
                                    ? texto.slice(0, 18) + "…"
                                    : texto;

                            }

                        }

                    }

                }

            }

        });

    }


    // =====================================
    // OCUPACIÓN DE EVENTOS PUBLICADOS
    // =====================================

    const canvasOcupacion =
        document.getElementById("reporte-ocupacion");

    if (canvasOcupacion) {

        new Chart(canvasOcupacion, {

            type: "doughnut",

            data: {

                labels: [
                    "Inscritos",
                    "Cupos disponibles"
                ],

                datasets: [{

                    data: [

                        datos.ocupacion.inscritos,
                        datos.ocupacion.disponibles

                    ],

                    backgroundColor: [
                        "#2563eb",
                        "#bfdbfe"
                    ],

                    borderWidth: 3,
                    borderColor: "#ffffff",
                    hoverOffset: 5

                }]

            },

            options: {

                responsive: true,
                maintainAspectRatio: false,
                cutout: "76%",

                plugins: {

                    legend: {
                        display: false
                    }

                }

            }

        });

    }


    // =====================================
    // DISTRIBUCIÓN POR ESTADO
    // =====================================

    const canvasEstados =
        document.getElementById("reporte-estados");

    if (canvasEstados) {

        const colores = {

            "Publicado": "#16a34a",
            "Finalizado": "#94a3b8",
            "Cancelado": "#dc2626"

        };

        new Chart(canvasEstados, {

            type: "doughnut",

            data: {

                labels: datos.estados.etiquetas,

                datasets: [{

                    data: datos.estados.cantidades,

                    backgroundColor:
                        datos.estados.etiquetas.map(
                            estado => colores[estado] || "#64748b"
                        ),

                    borderWidth: 3,
                    borderColor: "#ffffff",
                    hoverOffset: 5

                }]

            },

            options: {

                responsive: true,
                maintainAspectRatio: false,
                cutout: "65%",

                plugins: {

                    legend: {
                        display: false
                    }

                }

            }

        });

    }

});
