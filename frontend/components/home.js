import { createSpinner, showSpinner, hideSpinner } from "../utils/spinner.js";

const USER_ID = 1;
const RECOMMENDATIONS_ENDPOINT = `/api/spots/recommendations?user_id=${USER_ID}`;

export default function renderHome() {
  const container = document.createElement("section");
  container.className = "home-view";

  const title = document.createElement("h1");
  title.textContent = "おすすめスポット";
  container.appendChild(title);

  const description = document.createElement("p");
  description.className = "home-view__lead";
  description.textContent = "利用状況に合わせて推奨されたスポット一覧です。";
  container.appendChild(description);

  const spinner = createSpinner();
  container.appendChild(spinner);
  showSpinner(spinner);

  const status = document.createElement("p");
  status.className = "home-view__status";
  status.textContent = "読み込み中...";
  container.appendChild(status);

  const grid = document.createElement("div");
  grid.className = "home-view__grid";
  container.appendChild(grid);

  fetchRecommendations()
    .then((spots) => {
      hideSpinner(spinner);
      spinner.remove();
      if (!spots.length) {
        status.textContent = "表示できるスポットがありません。";
        return;
      }

      status.remove();
      spots.forEach((spot) => grid.appendChild(createSpotCard(spot)));
    })
    .catch((error) => {
      console.error("Failed to load recommendations", error);
      status.textContent = "スポットの取得に失敗しました。";
      hideSpinner(spinner);
      spinner.remove();
    });

  return container;
}

async function fetchRecommendations() {
  const response = await fetch(RECOMMENDATIONS_ENDPOINT, {
    headers: { "Accept": "application/json" },
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

function createSpotCard(spot) {
  const card = document.createElement("article");
  card.className = "spot-card";

  const image = document.createElement("img");
  image.className = "spot-card__image";
  image.src = `https://picsum.photos/seed/${spot.id}/400/240`;
  image.alt = `${spot.name} のイメージ`;
  card.appendChild(image);

  const body = document.createElement("div");
  body.className = "spot-card__body";
  card.appendChild(body);

  const name = document.createElement("h2");
  name.className = "spot-card__title";
  name.textContent = spot.name;
  body.appendChild(name);

  const meta = document.createElement("p");
  meta.className = "spot-card__meta";
  meta.textContent = [spot.category_main ?? "カテゴリ未設定", spot.city ?? "エリア未設定"].join(" · ");
  body.appendChild(meta);

  const footer = document.createElement("div");
  footer.className = "spot-card__footer";
  body.appendChild(footer);

  const detailButton = document.createElement("button");
  detailButton.className = "spot-card__detail";
  detailButton.type = "button";
  detailButton.textContent = "詳細を見る";
  detailButton.addEventListener("click", () => {
    window.router?.push(`/detail?spot_id=${spot.id}`);
  });
  footer.appendChild(detailButton);

  const distanceLabel = document.createElement("span");
  distanceLabel.className = "spot-card__distance";
  distanceLabel.textContent = formatDistance(spot.distance_km);
  footer.appendChild(distanceLabel);

  const favoriteButton = document.createElement("button");
  favoriteButton.className = "spot-card__favorite";
  favoriteButton.type = "button";
  favoriteButton.textContent = "☆ お気に入り";
  favoriteButton.addEventListener("click", () => handleFavorite(spot, favoriteButton));
  footer.appendChild(favoriteButton);

  return card;
}

function formatDistance(distanceKm) {
  const numeric = Number(distanceKm);
  if (!Number.isFinite(numeric)) {
    return "距離情報なし";
  }
  if (numeric < 1) {
    return `${Math.round(numeric * 1000)} m`;
  }
  return `${numeric.toFixed(1)} km`;
}

async function handleFavorite(spot, button) {
  try {
    button.disabled = true;
    const response = await fetch(`/api/users/${USER_ID}/favorites/${spot.id}`, {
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
