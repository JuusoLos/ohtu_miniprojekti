const citationCheckboxes = document.querySelectorAll(".source-card-checkbox");
const selectionButton = document.querySelector("#toggle-citation-selection");
const deleteButton = document.querySelector("#delete-citations-button");
const bibtexButton = document.querySelector("#generate-bibtex-button");
const selectionForm = document.querySelector("#citation-selection-form");

function updateSelectionButton() {
  const hasSelection = Array.from(citationCheckboxes).some(
    (checkbox) => checkbox.checked
  );
  selectionButton.textContent = hasSelection
    ? "Tyhjennä valinnat"
    : "Valitse kaikki";
  deleteButton.classList.toggle("is-selected", hasSelection);
  bibtexButton.classList.toggle("is-selected", hasSelection);
}

if (selectionButton && deleteButton && bibtexButton) {
  selectionButton.addEventListener("click", () => {
    const hasSelection = Array.from(citationCheckboxes).some(
      (checkbox) => checkbox.checked
    );
    citationCheckboxes.forEach((checkbox) => {
      checkbox.checked = !hasSelection;
    });
    updateSelectionButton();
  });

  citationCheckboxes.forEach((checkbox) => {
    checkbox.addEventListener("change", () => {
      citationCheckboxes.forEach((copy) => {
        if (copy.value === checkbox.value) {
          copy.checked = checkbox.checked;
        }
      });
      updateSelectionButton();
    });
  });

  updateSelectionButton();
}

if (selectionForm) {
  selectionForm.addEventListener("submit", (event) => {
    const selectedIds = Array.from(
      selectionForm.querySelectorAll(".source-card-checkbox:checked"),
      (checkbox) => checkbox.value
    );
    const selectedCount = new Set(selectedIds).size;
    if (selectedCount === 0) {
      event.preventDefault();
      return;
    }

    if (event.submitter?.id !== "delete-citations-button") {
      return;
    }

    const confirmed = window.confirm(
      `Haluatko varmasti poistaa ${selectedCount} lähdettä?`
    );
    if (!confirmed) {
      event.preventDefault();
    }
  });
}
