
document.addEventListener("DOMContentLoaded", () => {

    // Inicializar iconos Lucide

    if (window.lucide) {

        window.lucide.createIcons();

    }


    // Elementos de navegación

    const body = document.body;

    const sidebar = document.getElementById("sidebar");

    const menuToggle =
        document.getElementById("menu-toggle");

    const overlay =
        document.getElementById("sidebar-overlay");


    // Las páginas públicas no tienen menú lateral

    if (!sidebar || !menuToggle || !overlay) {

        return;

    }


    const pantallaMovil =
        window.matchMedia("(max-width: 900px)");


    function sincronizarMenu() {

        const abierto = pantallaMovil.matches
            ? body.classList.contains("sidebar-open")
            : !body.classList.contains("sidebar-collapsed");

        menuToggle.setAttribute(
            "aria-expanded",
            String(abierto)
        );

        sidebar.inert = !abierto;

        overlay.hidden = !(
            pantallaMovil.matches && abierto
        );

    }


    function cerrarMenuMovil() {

        body.classList.remove("sidebar-open");

        sincronizarMenu();

        menuToggle.focus();

    }


    function alternarMenu() {

        if (pantallaMovil.matches) {

            body.classList.toggle("sidebar-open");

        } else {

            body.classList.toggle("sidebar-collapsed");

            try {

                localStorage.setItem(
                    "sidebar-collapsed",
                    String(
                        body.classList.contains(
                            "sidebar-collapsed"
                        )
                    )
                );

            } catch (error) {

                // El menú funciona aunque el navegador
                // no permita utilizar localStorage.

            }

        }

        sincronizarMenu();

    }


    // Recuperar preferencia del usuario

    try {

        const preferencia =
            localStorage.getItem("sidebar-collapsed");

        if (preferencia === "true") {

            body.classList.add("sidebar-collapsed");

        }

    } catch (error) {

        // Continuar con el menú predeterminado.

    }


    // Abrir y cerrar menú

    menuToggle.addEventListener(
        "click",
        alternarMenu
    );


    // Cerrar al pulsar fuera del menú

    overlay.addEventListener(
        "click",
        cerrarMenuMovil
    );


    // Cerrar con la tecla Escape

    document.addEventListener("keydown", (evento) => {

        if (
            evento.key === "Escape"
            && body.classList.contains("sidebar-open")
        ) {

            cerrarMenuMovil();

        }

    });


    // Adaptar navegación al tamaño de pantalla

    pantallaMovil.addEventListener("change", () => {

        body.classList.remove("sidebar-open");

        sincronizarMenu();

    });


    // Cerrar menú móvil al navegar

    sidebar.querySelectorAll(".sidebar-link")
        .forEach((enlace) => {

            enlace.addEventListener("click", () => {

                if (pantallaMovil.matches) {

                    cerrarMenuMovil();

                }

            });

        });


    sincronizarMenu();

});
