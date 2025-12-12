export function buildGoogleMapsUrl({ latitude, longitude, query }) {
  const params = new URLSearchParams();

  if (typeof latitude === "number" && typeof longitude === "number") {
    params.set("api", "1");
    params.set("query", `${latitude},${longitude}`);
  } else if (query) {
    params.set("api", "1");
    params.set("query", query);
  } else {
    throw new Error("Either latitude/longitude or query must be provided");
  }

  return `https://www.google.com/maps/search/?${params.toString()}`;
}
