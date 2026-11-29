const bibtexOutput = document.querySelector(".bibtex-output");
const copyBibtexButton = document.querySelector("#copy-bibtex-button");
const copyFeedback = document.querySelector("#copy-feedback");

if (bibtexOutput && copyBibtexButton && copyFeedback) {
  copyBibtexButton.addEventListener("click", async () => {
    copyBibtexButton.textContent = "Kopioi leikepöydälle";
    copyFeedback.textContent = "";

    try {
      await navigator.clipboard.writeText(bibtexOutput.textContent);
      copyBibtexButton.textContent = "Kopioitu!";
    } catch (error) {
      console.error("BibTeX-tekstin kopiointi leikepöydälle epäonnistui.", error);
      copyFeedback.textContent =
        "Kopiointi epäonnistui. Tarkista selaimen leikepöytäoikeudet.";
    }
  });
}
