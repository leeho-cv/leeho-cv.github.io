"use strict";

const spellButton = document.querySelector(".lumos-button");
const spellStatus = document.querySelector("#spell-status");

if (spellButton) {
  spellButton.hidden = false;
  const spellHint = document.querySelector(".skill-footnote");
  if (spellHint) spellHint.hidden = false;
  spellButton.addEventListener("click", () => {
    const illuminated = spellButton.getAttribute("aria-pressed") !== "true";
    document.body.dataset.lumos = illuminated ? "on" : "off";
    spellButton.setAttribute("aria-pressed", String(illuminated));
    spellButton.setAttribute("aria-label", illuminated ? "施展诺克斯，熄灭荧光" : "施展荧光闪烁，点亮页面");
    spellButton.querySelector("span").textContent = illuminated ? "Nox" : "Lumos";
    if (spellStatus) spellStatus.textContent = illuminated ? "荧光闪烁。城堡被温暖的光照亮了。" : "诺克斯。城堡回到了安静的夜色中。";
  });
}

const photoDialog = document.querySelector(".photo-dialog");

if (photoDialog && typeof photoDialog.showModal === "function") {
  const dialogImage = photoDialog.querySelector(".dialog-image");
  const dialogCaption = photoDialog.querySelector("#dialog-caption");
  const closeButton = photoDialog.querySelector(".dialog-close");
  let opener = null;

  document.querySelectorAll(".photo-link").forEach((link) => {
    link.addEventListener("click", (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      dialogImage.src = link.href;
      dialogImage.alt = link.querySelector("img").alt;
      dialogCaption.textContent = link.closest("figure").querySelector("h3").textContent;
      photoDialog.showModal();
      closeButton.focus();
    });
  });

  closeButton.addEventListener("click", () => photoDialog.close());
  photoDialog.addEventListener("click", (event) => {
    if (event.target !== photoDialog) return;
    const rect = photoDialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) {
      photoDialog.close();
    }
  });
  photoDialog.addEventListener("close", () => {
    dialogImage.removeAttribute("src");
    if (opener?.isConnected) opener.focus({ preventScroll: true });
  });
}
