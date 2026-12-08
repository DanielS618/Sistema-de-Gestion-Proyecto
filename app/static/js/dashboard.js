
document.addEventListener("DOMContentLoaded", () => {

    if (!window.Chart) {

        document.querySelectorAll(".chart-container")
            .forEach(contenedor => {

                contenedor.textContent =
                    "No fue posible cargar el gráfico.";

            });

        return;

    }


    Chart.defaults.font.family = "Inter, sans-serif";

    Chart.defaults.color = "#64748b";


    function obtenerDatos(id) {

        const elemento = document.getElementById(id);

        return elemento
            ? JSON.parse(elemento.textContent)
            : null;

    }


    // Gráfico de inscripciones y capacidad

    const canvasInscripciones =
        document.getElementById("grafico-inscripciones");

    const datosInscripciones =
        obtenerDatos("datos-inscripciones");


    if (canvasInscripciones && datosInscripciones) {

        new Chart(canvasInscripciones, {

            type: "bar",

            data: {

                labels: datosInscripciones.etiquetas,

                datasets: [

                    {

                        label: "Inscritos",

                        data: datosInscripciones.inscritos,

                        backgroundColor: "#2563eb",

                        borderRadius: 6

                    },

                    {

                        label: "Capacidad",

                        data: datosInscripciones.capacidad,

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

                            padding: 18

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


    // Gráfico de distribución de usuarios

    const canvasUsuarios =
        document.getElementById("grafico-usuarios");

    const datosUsuarios =
        obtenerDatos("datos-usuarios");


    if (canvasUsuarios && datosUsuarios) {

        const roles = [

            "Administrador",

            "Organizador",

            "Participante"

        ];


        new Chart(canvasUsuarios, {

            type: "doughnut",

            data: {

                labels: roles,

                datasets: [{

                    data: roles.map(
                        rol => datosUsuarios[rol] || 0
                    ),

                    backgroundColor: [

                        "#14233e",

                        "#60a5fa",

                        "#2563eb"

                    ],

                    borderWidth: 3,

                    borderColor: "#ffffff",

                    hoverOffset: 5

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "72%",

                plugins: {

                    legend: {

                        display: false

                    }

                }

            }

        });

    }

});
