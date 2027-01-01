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
    let detail = data?.detail;
    if (Array.isArray(detail)) {
      detail = detail
        .map((e) => `${e.loc.at(-1)}: ${e.msg.replace("Value error, ", "")}`)
        .join(", ");
    }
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
  // The login endpoint expects form data, not JSON
  const data = await request("/auth/login", {
    method: "POST",
    body: new URLSearchParams({ username: email, password }),
  });
  localStorage.setItem("token", data.access_token);
}

export async function logout() {
  try {
    await request("/auth/logout", { method: "POST" });
  } catch {
    // Log out in the browser even if the server returns an error
  } finally {
    localStorage.removeItem("token");
  }
}

export const getMe = () => request("/auth/me");

export const getExpenses = (params) => {
  // Do not send empty values in the URL
  const query = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== ""));
  return request(`/expenses?${query}`);
};
export const getSummary = () => request("/expenses/summary");
export const addExpense = (expense) => request("/expenses", json("POST", expense));
export const updateExpense = (id, expense) => request(`/expenses/${id}`, json("PUT", expense));
export const deleteExpense = (id) => request(`/expenses/${id}`, { method: "DELETE" });

export const getBudgets = (month) => request(`/budgets?month=${month}`);
export const getBudgetStatus = (month) => request(`/budgets/status?month=${month}`);
export const addBudget = (budget) => request("/budgets", json("POST", budget));
export const updateBudget = (id, budget) => request(`/budgets/${id}`, json("PUT", budget));

export async function exportCsv(month) {
  const res = await fetch(`${BASE}/expenses/export?month=${month}`, {
    headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
  });
  if (!res.ok) throw new Error("Export failed");
  const link = document.createElement("a");
  link.href = URL.createObjectURL(await res.blob());
  link.download = `expenses-${month}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
}