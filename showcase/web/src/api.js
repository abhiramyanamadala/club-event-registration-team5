export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(method, url, data) {
  const opts = { method, credentials: "same-origin", headers: {} };
  if (data !== undefined || method !== "GET") {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(data ?? {});
  }
  const res = await fetch("/api" + url, opts);
  let json = {};
  try {
    json = await res.json();
  } catch {
    /* empty body */
  }
  if (!res.ok) throw new ApiError(json.error || `Something went wrong (${res.status}).`, res.status);
  return json;
}

export const api = {
  get: (url) => request("GET", url),
  post: (url, data) => request("POST", url, data),
  put: (url, data) => request("PUT", url, data),
  del: (url, data) => request("DELETE", url, data),
};

export const rupees = (n) => (n === 0 ? "Free" : "₹" + Number(n).toLocaleString("en-IN"));
export const money = (n) => "₹" + Number(n).toLocaleString("en-IN");

export function fmtDate(iso, opts = { weekday: "short", day: "numeric", month: "short" }) {
  return new Date(iso + "T00:00:00").toLocaleDateString("en-IN", opts);
}
export function fmtTime(t) {
  const [h, m] = t.split(":").map(Number);
  const ap = h >= 12 ? "PM" : "AM";
  return `${((h + 11) % 12) + 1}:${String(m).padStart(2, "0")} ${ap}`;
}
export function fmtStamp(iso) {
  return new Date(iso).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });
}
