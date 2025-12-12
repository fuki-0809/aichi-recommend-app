export default function renderSettings() {
  const container = document.createElement("section");
  container.innerHTML = `
    <h1>Settings</h1>
    <p>Adjust your preferences and system configuration.</p>
  `;
  return container;
}
