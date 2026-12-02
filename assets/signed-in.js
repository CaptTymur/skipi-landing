/* Дело № 397: человек уже вошёл в Skipi — не предлагать ему «Log in».
   Справа вверху: кто вошёл и куда идти — Skipi в браузере или приложение на компьютер.
   Сайт статический, поэтому спрашиваем сервер аккаунтов; гость и любая ошибка — страница как была. */
(function () {
    "use strict";
    if (!window.fetch) { return; }
    var ACCOUNT = "https://account.skipi.app";
    function link(cls, href, text) {
        var a = document.createElement("a");
        a.className = cls; a.href = href; a.textContent = text;
        return a;
    }
    fetch(ACCOUNT + "/api/site/session", { credentials: "include" })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (s) {
            if (!s || !s.logged_in) { return; }
            document.querySelectorAll('a[href^="' + ACCOUNT + '/login"], a.ghost[href="' + ACCOUNT + '/"]')
                .forEach(function (a) { a.classList.add("signed-in-gone"); });
            var box = document.createElement("div");
            box.className = "signed-in";
            box.setAttribute("data-qa", "signed-in");
            var who = document.createElement("span");
            who.className = "signed-in-who";
            who.textContent = "Signed in";
            if (s.label) {
                who.textContent = "Signed in as ";
                var b = document.createElement("b");
                b.textContent = s.label;
                who.appendChild(b);
            }
            box.appendChild(who);
            box.appendChild(link("cta cta-bar", ACCOUNT + "/", "Open Skipi web"));
            box.appendChild(link("signed-in-desktop", "/downloads", "Desktop app"));
            var bar = document.querySelector(".voyage-bar");
            if (bar) { bar.appendChild(box); }
            else { box.classList.add("signed-in-corner"); document.body.appendChild(box); }
        })
        .catch(function () { /* нет связи с сервером аккаунтов — оставляем «Log in» */ });
})();
