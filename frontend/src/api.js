const BASE = "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const token = localStorage.getItem("token");
  const res = await fetch(BASE + path, {
    ...options,
    headers: {
      ...options.headers,
      ...(token && { Authorization: `Bearer ${token}` }),
    },
  });

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    if (res.status === 401) localStorage.removeItem("token");
    const detail = data?.detail;
    throw new Error(typeof detail === "string" ? detail : "Request failed");
  }
  return data;
}

const json = (method, body) => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const register = (user) => request("/auth/register", json("POST", user));

export async function login(email, password) {
  // login form data-va anuppanum, JSON illa
  const data = await request("/auth/login", {
    method: "POST",
    body: new URLSearchParams({ username: email, password }),
  });
  localStorage.setItem("token", data.access_token);
}

export const logout = () => localStorage.removeItem("token");
export const getMe = () => request("/auth/me");

export const getExpenses = (params) => {
  // empty values-a URL-la anuppa koodadhu
  const query = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== ""));
  return request(`/expenses?${query}`);
};
export const getSummary = () => request("/expenses/summary");
export const addExpense = (expense) => request("/expenses", json("POST", expense));
export const updateExpense = (id, expense) => request(`/expenses/${id}`, json("PUT", expense));
export const deleteExpense = (id) => request(`/expenses/${id}`, { method: "DELETE" });