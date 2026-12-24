import {
  USELET_CATEGORIES,
  USELET_PRODUCTS,
  USELET_BOOKINGS,
  USELET_REVIEWS,
  PLATFORM_SETTINGS
} from "./data.js";

// Toggle this to false when Flask backend is running on http://127.0.0.1:5000
export const USE_MOCK_DATA = true;
export const API_BASE_URL = "http://127.0.0.1:5000/api";

const STORAGE_KEYS = {
  USER: "uselet_user",
  PRODUCTS: "uselet_products",
  BOOKINGS: "uselet_bookings",
  REVIEWS: "uselet_reviews",
  SETTINGS: "uselet_settings"
};

const DATA_VERSION = "v4";

function initMockStore() {
  if (localStorage.getItem("uselet_data_version") !== DATA_VERSION) {
    localStorage.setItem(STORAGE_KEYS.PRODUCTS, JSON.stringify(USELET_PRODUCTS));
    localStorage.setItem("uselet_data_version", DATA_VERSION);
  }
  if (!localStorage.getItem(STORAGE_KEYS.BOOKINGS)) {
    localStorage.setItem(STORAGE_KEYS.BOOKINGS, JSON.stringify(USELET_BOOKINGS));
  }
  if (!localStorage.getItem(STORAGE_KEYS.REVIEWS)) {
    localStorage.setItem(STORAGE_KEYS.REVIEWS, JSON.stringify(USELET_REVIEWS));
  }
  if (!localStorage.getItem(STORAGE_KEYS.SETTINGS)) {
    localStorage.setItem(STORAGE_KEYS.SETTINGS, JSON.stringify(PLATFORM_SETTINGS));
  }
}

initMockStore();

export function getStoredUser() {
  const raw = localStorage.getItem(STORAGE_KEYS.USER);
  if (!raw) return null;
  const user = JSON.parse(raw);
  if (user.full_name === "Vikram Menon") {
    user.full_name = "Surya Prakash";
    user.email = "surya.prakash@uselet.in";
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(user));
  }
  return user;
}

export function setStoredUser(user) {
  if (user) {
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(user));
  } else {
    localStorage.removeItem(STORAGE_KEYS.USER);
  }
}

export function getMockProducts() {
  return JSON.parse(localStorage.getItem(STORAGE_KEYS.PRODUCTS) || "[]");
}

export function saveMockProducts(products) {
  localStorage.setItem(STORAGE_KEYS.PRODUCTS, JSON.stringify(products));
}

export function getMockBookings() {
  return JSON.parse(localStorage.getItem(STORAGE_KEYS.BOOKINGS) || "[]");
}

export function saveMockBookings(bookings) {
  localStorage.setItem(STORAGE_KEYS.BOOKINGS, JSON.stringify(bookings));
}

export function getMockReviews() {
  return JSON.parse(localStorage.getItem(STORAGE_KEYS.REVIEWS) || "[]");
}

export function saveMockReviews(reviews) {
  localStorage.setItem(STORAGE_KEYS.REVIEWS, JSON.stringify(reviews));
}

export function getMockSettings() {
  return JSON.parse(localStorage.getItem(STORAGE_KEYS.SETTINGS) || "{}");
}

export function saveMockSettings(settings) {
  localStorage.setItem(STORAGE_KEYS.SETTINGS, JSON.stringify(settings));
}

export async function apiRequest(endpoint, options = {}) {
  if (!USE_MOCK_DATA) {
    const res = await fetch(`${API_BASE_URL}${endpoint}`, {
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {})
      },
      ...options
    });
    return res.json();
  }

  // Mocked responses for standalone frontend demo
  if (endpoint === "/categories/") {
    return { success: true, data: USELET_CATEGORIES };
  }
  if (endpoint.startsWith("/products/")) {
    const id = parseInt(endpoint.split("/")[2], 10);
    if (!isNaN(id)) {
      const p = getMockProducts().find((x) => x.id === id);
      return p
        ? { success: true, data: p }
        : { success: false, message: "Product not found" };
    }
    const approved = getMockProducts().filter(
      (p) => p.approval_status === "approved" && p.listing_status === "active"
    );
    return { success: true, data: approved };
  }

  return { success: true, data: {} };
}
