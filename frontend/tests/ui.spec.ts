// @ts-nocheck
import { test, expect } from "@playwright/test";

const BASE_URL = process.env.PLAYWRIGHT_BASE_URL ?? "http://localhost:5173";

const mockRecommendations = [
  {
    id: 1,
    name: "テストスポットA",
    category_main: "カテゴリA",
    city: "名古屋市",
    price_level: 2,
    score: 0.9,
    distance_km: 1.2,
  },
  {
    id: 2,
    name: "テストスポットB",
    category_main: "カテゴリB",
    city: "豊田市",
    price_level: 3,
    score: 0.8,
    distance_km: 5.4,
  },
];

const mockSpotDetail = {
  id: 1,
  name: "テストスポットA",
  category_main: "カテゴリA",
  city: "名古屋市",
  price_level: 2,
  intro_text: "テストスポットAの紹介文です。",
};

async function stubApis(page) {
  await page.route("**/api/spots/recommendations?**", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(mockRecommendations),
    });
  });

  await page.route("**/api/spots/1", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(mockSpotDetail),
    });
  });
}

test.describe("Lo AI Frontend", () => {
  test.beforeEach(async ({ page }) => {
    await stubApis(page);
  });

  test("ホーム画面が表示される", async ({ page }) => {
    await page.goto(BASE_URL);

    await expect(page.getByRole("heading", { name: "おすすめスポット" })).toBeVisible();
    await expect(page.locator(".home-view__lead")).toContainText("推奨されたスポット");
  });

  test("推薦カードが表示される", async ({ page }) => {
    await page.goto(BASE_URL);

    const cards = page.locator(".spot-card");
    await expect(cards).toHaveCount(mockRecommendations.length);
    await expect(cards.nth(0)).toContainText("テストスポットA");
    await expect(cards.nth(1)).toContainText("テストスポットB");
  });

  test("詳細画面に遷移できる", async ({ page }) => {
    await page.goto(BASE_URL);

    await page.getByRole("button", { name: "詳細を見る" }).first().click();

    await expect(page.getByRole("heading", { name: "テストスポットA" })).toBeVisible();
    await expect(page.getByText("カテゴリA · 名古屋市")).toBeVisible();
  });
});
