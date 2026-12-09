/* Registro do service worker e botão "Instalar app" (add-installable-app). */
(function () {
  function register() {
    navigator.serviceWorker.register("/sw.js").catch(function () {});
  }
  if ("serviceWorker" in navigator) {
    // O React pode inserir este script depois do "load": nesse caso registra na hora.
    if (document.readyState === "complete") register();
    else window.addEventListener("load", register);
  }
  var deferred = null;
  function buttons() { return document.querySelectorAll("[data-install-app]"); }
  function show(visible) {
    buttons().forEach(function (b) { b.hidden = !visible; });
  }
  window.addEventListener("beforeinstallprompt", function (event) {
    event.preventDefault();
    deferred = event;
    show(true);
  });
  window.addEventListener("appinstalled", function () { deferred = null; show(false); });
  document.addEventListener("click", function (event) {
    var target = event.target.closest ? event.target.closest("[data-install-app]") : null;
    if (!target || !deferred) return;
    deferred.prompt();
    deferred.userChoice.finally(function () { deferred = null; show(false); });
  });
  // Botões que aparecem depois (navegação sem recarregar) recebem o estado atual.
  new MutationObserver(function () { if (deferred) show(true); })
    .observe(document.documentElement, { childList: true, subtree: true });
})();
