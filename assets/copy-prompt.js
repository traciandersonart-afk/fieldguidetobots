/**
 * Copy a starter prompt from a <pre class="prompt"> next to a .copy-prompt button.
 * Also opens a guide's prompt panel when the URL hash is #guide-… or #try-….
 */
(function () {
  "use strict";

  function copyText(text, btn) {
    function ok() {
      btn.setAttribute("data-copied", "true");
      btn.textContent = "Copied";
      window.setTimeout(function () {
        btn.removeAttribute("data-copied");
        btn.textContent = "Copy";
      }, 1600);
    }
    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); ok(); } catch (e) {}
      document.body.removeChild(ta);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(ok).catch(fallback);
    } else {
      fallback();
    }
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest(".copy-prompt");
    if (!btn) return;
    var box = btn.closest("li, .start-prompt");
    var pre = box && box.querySelector("pre.prompt");
    if (!pre) return;
    copyText(pre.textContent.replace(/^\n|\n$/g, ""), btn);
  });

  function openFromHash() {
    var id = (location.hash || "").replace(/^#/, "");
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var details = el.classList.contains("try") ? el : el.querySelector("details.try");
    if (details) details.setAttribute("open", "");
    if (el.scrollIntoView) {
      el.scrollIntoView({ block: "start" });
    }
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", openFromHash);
  } else {
    openFromHash();
  }
  window.addEventListener("hashchange", openFromHash);
})();
