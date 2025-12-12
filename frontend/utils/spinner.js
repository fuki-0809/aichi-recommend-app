export function createSpinner() {
  const spinner = document.createElement("div");
  spinner.className = "loading-spinner is-hidden";
  spinner.setAttribute("role", "status");
  spinner.setAttribute("aria-live", "polite");
  return spinner;
}

export function showSpinner(spinner) {
  if (!spinner) {
    return;
  }
  spinner.classList.remove("is-hidden");
}

export function hideSpinner(spinner) {
  if (!spinner) {
    return;
  }
  spinner.classList.add("is-hidden");
}
