import { createSpinner, showSpinner, hideSpinner } from "../utils/spinner.js";

const DEFAULT_USER_ID = 1;
const DEFAULT_SPOT_ID = 1;

export default function renderDetail(spotId = DEFAULT_SPOT_ID) {
  const container = document.createElement("section");
  container.className = "detail-view";

  const spinner = createSpinner();
  container.appendChild(spinner);
  showSpinner(spinner);

  const status = document.createElement("p");
  status.className = "detail-view__status";
  status.textContent = "読み込み中...";
  container.appendChild(status);

  fetchSpot(spotId)
    .then((spot) => {
      hideSpinner(spinner);
      spinner.remove();
      status.remove();
      container.appendChild(buildSpotDetail(spot));
    })
    .catch((error) => {
      console.error("Failed to load spot", error);
      status.textContent = "スポット情報の取得に失敗しました。";
      hideSpinner(spinner);
      spinner.remove();
    });

  return container;
}

async function fetchSpot(id) {
  const response = await fetch(`/api/spots/${id}`, {
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch spot: ${response.status}`);
  }
  return response.json();
}

function buildSpotDetail(spot) {
  const fragment = document.createDocumentFragment();

  const header = document.createElement("header");
  header.className = "detail-view__header";
  fragment.appendChild(header);

  const title = document.createElement("h1");
  title.textContent = spot.name;
  header.appendChild(title);

  const meta = document.createElement("p");
  meta.className = "detail-view__meta";
  meta.textContent = [spot.category_main ?? "カテゴリ未設定", spot.city ?? "エリア未設定"].join(" · ");
  header.appendChild(meta);

  const hero = document.createElement("img");
  hero.className = "detail-view__image";
  hero.src = `https://picsum.photos/seed/detail-${spot.id}/960/540`;
  hero.alt = `${spot.name} のイメージ写真`;
  fragment.appendChild(hero);

  const description = document.createElement("p");
  description.className = "detail-view__description";
  description.textContent = `${spot.name} の詳細情報がここに表示されます。`; // プレースホルダー
  fragment.appendChild(description);

  const actions = document.createElement("div");
  actions.className = "detail-view__actions";
  fragment.appendChild(actions);

  const mapLink = document.createElement("a");
  mapLink.className = "detail-view__map";
  mapLink.href = buildMapUrl(spot);
  mapLink.target = "_blank";
  mapLink.rel = "noopener noreferrer";
  mapLink.textContent = "地図で見る";
  actions.appendChild(mapLink);

  const favoriteButton = document.createElement("button");
  favoriteButton.type = "button";
  favoriteButton.className = "detail-view__favorite";
  favoriteButton.textContent = "☆ お気に入り";
  favoriteButton.addEventListener("click", () => handleFavorite(spot, favoriteButton));
  actions.appendChild(favoriteButton);

  const visitedButton = document.createElement("button");
  visitedButton.type = "button";
  visitedButton.className = "detail-view__visited";
  visitedButton.textContent = "✓ 行った！";
  visitedButton.addEventListener("click", () => handleVisited(spot));
  actions.appendChild(visitedButton);

  return fragment;
}

function buildMapUrl(spot) {
  const query = encodeURIComponent(`${spot.name} ${spot.city ?? ""}`.trim());
  return `https://www.google.com/maps/search/?api=1&query=${query}`;
}

async function handleFavorite(spot, button) {
  try {
    button.disabled = true;
    const response = await fetch(`/api/users/${DEFAULT_USER_ID}/favorites/${spot.id}`, {
      method: "POST",
      headers: { Accept: "application/json" },
    });
    if (!response.ok) {
      throw new Error(`Favorite request failed: ${response.status}`);
    }
    button.classList.add("is-favorited");
    button.textContent = "★ お気に入り済み";
    alert(`${spot.name} をお気に入りに追加しました。`);
  } catch (error) {
    console.error("Favorite registration failed", error);
    alert("お気に入り登録に失敗しました。");
    button.disabled = false;
  }
}

async function handleVisited(spot) {
  try {
    await fetch("/api/interactions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({
        user_id: DEFAULT_USER_ID,
        spot_id: spot.id,
        action_type: "visit",
        dwell_time_sec: 0,
        timestamp: new Date().toISOString(),
      }),
    });
    alert(`${spot.name} に行った！を登録しました。`);
  } catch (error) {
    console.error("Visited registration failed", error);
    alert("行った！の登録に失敗しました。");
  }
}
