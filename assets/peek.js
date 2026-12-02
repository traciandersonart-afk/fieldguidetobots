(function () {
  var dialog = document.querySelector(".peek-dialog");
  if (!dialog || !dialog.showModal) return;
  var big = dialog.querySelector("img");
  var closeBtn = dialog.querySelector(".peek-close");
  document.querySelectorAll(".peek-open").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var img = btn.querySelector("img");
      big.src = img.currentSrc || img.src;
      big.alt = img.alt;
      dialog.showModal();
    });
  });
  closeBtn.addEventListener("click", function () {
    dialog.close();
  });
  dialog.addEventListener("click", function (event) {
    var rect = dialog.getBoundingClientRect();
    var inside = event.clientX >= rect.left && event.clientX <= rect.right && event.clientY >= rect.top && event.clientY <= rect.bottom;
    if (!inside) dialog.close();
  });
  dialog.addEventListener("close", function () {
    big.removeAttribute("src");
    big.alt = "";
  });
})();
