const DEFAULT_HEADERS = {
  Accept: "application/json",
};

async function request(path, options = {}) {
  const config = {
    ...options,
    headers: {
      ...DEFAULT_HEADERS,
      ...(options.headers ?? {}),
    },
  };

  const response = await fetch(path, config);
  if (!response.ok) {
    const text = await response.text();
    const error = new Error(`Request failed with status ${response.status}`);
    error.status = response.status;
    error.body = text;
    throw error;
  }

  const contentType = response.headers.get("content-type") ?? "";
  if (contentType.includes("application/json")) {
    return response.json();
  }

  return response.text();
}

export async function apiGet(path, options = {}) {
  return request(path, { ...options, method: "GET" });
}

export async function apiPost(path, body, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers ?? {}),
  };

  return request(path, {
    ...options,
    method: "POST",
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
}
