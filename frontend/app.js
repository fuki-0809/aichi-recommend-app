import renderHome from "./components/home.js";
import renderDetail from "./components/detail.js";
import renderSettings from "./components/settings.js";

const app = document.getElementById("app");

const staticPage = (title, message) => () => {
  const section = document.createElement("section");
  section.className = "static-view";
  const heading = document.createElement("h1");
  heading.textContent = title;
  const paragraph = document.createElement("p");
  paragraph.textContent = message;
  section.append(heading, paragraph);
  return section;
};

const routes = {
  "/": () => renderHome(),
  "/about": staticPage("About", "Lo AI の概要を紹介します。"),
  "/help": staticPage("Help", "router.push(path) で画面遷移できます。"),
  "/detail": (params) => {
    const spotId = Number.parseInt(params.get("spot_id") ?? params.get("id") ?? "1", 10);
    return renderDetail(Number.isNaN(spotId) ? undefined : spotId);
  },
  "/settings": () => renderSettings(),
};

const router = {
  push(path) {
    const normalized = path.startsWith("#") ? path.slice(1) : path;
    window.location.hash = `#${normalized}`;
    pageRenderer();
  },
};

function pageRenderer() {
  const hash = window.location.hash.slice(1) || "/";
  const [rawPath, queryString = ""] = hash.split("?");
  const path = rawPath || "/";
  const handler = routes[path] ?? routes["/"];
  const params = new URLSearchParams(queryString);

  app.innerHTML = `
    <nav>
      <button data-route="/">Home</button>
      <button data-route="/about">About</button>
      <button data-route="/help">Help</button>
      <button data-route="/settings">Settings</button>
    </nav>
    <main class="view-root"></main>
  `;

  const viewRoot = app.querySelector(".view-root");
  const node = handler(params);
  if (node) {
    viewRoot.appendChild(node);
  }

  app.querySelectorAll("[data-route]").forEach((element) => {
    element.addEventListener("click", (event) => {
      event.preventDefault();
      router.push(element.dataset.route);
    });
  });
}

window.addEventListener("hashchange", pageRenderer);

window.router = router;
window.pageRenderer = pageRenderer;

const headerToggle = document.querySelector(".site-header__toggle");
const headerNav = document.querySelector(".site-header__nav");

if (headerToggle && headerNav) {
  headerToggle.addEventListener("click", () => {
    const isOpen = headerNav.classList.toggle("is-open");
    headerToggle.setAttribute("aria-expanded", String(isOpen));
  });

  headerNav.querySelectorAll("a").forEach((anchor) => {
    anchor.addEventListener("click", () => {
      headerNav.classList.remove("is-open");
      headerToggle.setAttribute("aria-expanded", "false");
    });
  });
}

pageRenderer();
