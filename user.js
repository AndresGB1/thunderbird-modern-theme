// Preferencias que el tema necesita. Thunderbird lee este archivo al arrancar.
// instalar.sh lo copia al perfil.

// Permite que Thunderbird cargue chrome/userChrome.css (sin esto, el tema no se ve).
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);

// Sin la página de inicio de Thunderbird ("Welcome to FREEDOM", donaciones) en el panel de
// lectura: cuando no hay un correo abierto, el panel queda en blanco, como en Gmail.
user_pref("mailnews.start_page.enabled", false);
