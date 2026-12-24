import { getStoredUser, setStoredUser } from "./api.js";

export function formatINR(amount) {
  const num = Number(amount || 0);
  return "₹" + num.toLocaleString("en-IN");
}

export function showToast(message, type = "success") {
  let container = document.getElementById("toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "toast-container";
    container.className = "toast-container";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3200);
}

export function renderNavbar(activePage = "home") {
  const nav = document.getElementById("navbar");
  if (!nav) return;

  const user = getStoredUser();
  let dashboardHref = "auth.html";
  let dashboardLabel = "Dashboard";
  if (user) {
    if (user.role === "seller") {
      dashboardHref = "seller.html";
      dashboardLabel = "Seller Dashboard";
    } else if (user.role === "admin") {
      dashboardHref = "admin.html";
      dashboardLabel = "Admin Panel";
    } else {
      dashboardHref = "buyer.html";
      dashboardLabel = "Buyer Dashboard";
    }
  }

  nav.innerHTML = `
    <div class="container navbar-inner">
      <a href="${user && user.role === "admin" ? "admin.html" : "index.html"}" class="brand">
        <img src="assets/uselet-logo-v3.png" alt="UseLet" style="height:34px;width:auto;object-fit:contain;display:block;mix-blend-mode:multiply;" />
      </a>
      <div class="nav-links">
        ${
          user && user.role === "admin"
            ? ``
            : `<a href="index.html" class="${activePage === "home" ? "active" : ""}">Explore</a>
               <a href="index.html#categories">Categories</a>
               <a href="index.html#how-it-works">How It Works</a>
               ${user ? `<a href="${dashboardHref}" class="${activePage === "dashboard" ? "active" : ""}">${dashboardLabel}</a>` : ""}`
        }
      </div>
      <div class="nav-actions">
        ${
          user
            ? `${user.role === "buyer" ? `<a href="buyer.html" class="btn btn-outline btn-sm" style="margin-right:12px;">My Bookings</a>` : ""}${user.role === "seller" ? `<a href="seller.html?action=add" class="btn btn-outline btn-sm" style="margin-right:12px;"><svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" fill="currentColor" viewBox="0 0 16 16"><path d="M8 15A7 7 0 1 1 8 1a7 7 0 0 1 0 14m0 1A8 8 0 1 0 8 0a8 8 0 0 0 0 16"/><path d="M8 4a.5.5 0 0 1 .5.5v3h3a.5.5 0 0 1 0 1h-3v3a.5.5 0 0 1-1 0v-3h-3a.5.5 0 0 1 0-1h3v-3A.5.5 0 0 1 8 4"/></svg> List New Product</a>` : ""}
               <a href="profile.html" title="View Profile & Payment History" style="font-size:0.85rem;color:var(--text-primary);text-decoration:none;padding:4px 8px;border-radius:6px;transition:background 0.15s;" onmouseover="this.style.background='rgba(15,23,42,0.08)'" onmouseout="this.style.background='transparent'">Hi, <strong>${user.full_name}</strong> (${user.role})</a>
               <button id="logout-btn" class="btn btn-outline btn-sm">Logout <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" fill="currentColor" viewBox="0 0 16 16"><path fill-rule="evenodd" d="M10 12.5a.5.5 0 0 1-.5.5h-8a.5.5 0 0 1-.5-.5v-9a.5.5 0 0 1 .5-.5h8a.5.5 0 0 1 .5.5v2a.5.5 0 0 0 1 0v-2A1.5 1.5 0 0 0 9.5 2h-8A1.5 1.5 0 0 0 0 3.5v9A1.5 1.5 0 0 0 1.5 14h8a1.5 1.5 0 0 0 1.5-1.5v-2a.5.5 0 0 0-1 0z"/><path fill-rule="evenodd" d="M15.854 8.354a.5.5 0 0 0 0-.708l-3-3a.5.5 0 0 0-.708.708L14.293 7.5H5.5a.5.5 0 0 0 0 1h8.793l-2.147 2.146a.5.5 0 0 0 .708.708z"/></svg></button>`
            : `<a href="auth.html" class="btn btn-outline btn-sm">Login</a>
               <a href="auth.html?mode=register" class="btn btn-primary btn-sm">Register</a>`
        }
      </div>
    </div>
  `;

  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      setStoredUser(null);
      showToast("Logged out successfully");
      setTimeout(() => (window.location.href = "index.html"), 500);
    });
  }
}

export function renderFooter(isAdmin = false) {
  if (!document.querySelector('link[href*="bootstrap-icons"]')) {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css";
    document.head.appendChild(link);
  }

  let footer = document.getElementById("site-footer");
  if (!footer) {
    footer = document.createElement("footer");
    footer.id = "site-footer";
    document.body.appendChild(footer);
  }

  if (isAdmin) {
    footer.className = "footer-compact";
    footer.innerHTML = `© 2026 USELET Admin Console • All Rights Reserved • Support: <a href="mailto:support@uselet.in" style="color:var(--primary);font-weight:600;">support@uselet.in</a>`;
    return;
  }

  footer.className = "footer";
  footer.innerHTML = `
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <img src="assets/uselet-logo-v3.png" alt="UseLet" class="footer-brand-logo" />
          <p style="color:#e2e8f0;font-weight:600;margin-bottom:8px;">Use what you need. Earn from what you own.</p>
          <p style="color:#94a3b8;font-size:0.84rem;line-height:1.6;">India's trusted peer-to-peer rental marketplace for cameras, electronics, tools, outdoor gear, and more.</p>
        </div>

        <div class="footer-col">
          <h4>Explore</h4>
          <ul class="footer-links">
            <li><a href="index.html#catalog"><i class="bi bi-grid"></i> Browse Products</a></li>
            <li><a href="index.html#categories"><i class="bi bi-tags"></i> Categories</a></li>
            <li><a href="index.html#how-it-works"><i class="bi bi-info-circle"></i> How It Works</a></li>
            <li><a href="auth.html?mode=register"><i class="bi bi-shop"></i> Become a Seller</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>Customer Support</h4>
          <ul class="footer-links">
            <li class="footer-contact-item"><i class="bi bi-envelope"></i> <a href="mailto:support@uselet.in">support@uselet.in</a></li>
            <li class="footer-contact-item"><i class="bi bi-telephone"></i> +91 XXXXX XXXXX</li>
            <li class="footer-contact-item"><i class="bi bi-clock"></i> Mon – Sat, 9:00 AM – 6:00 PM IST</li>
            <li class="footer-contact-item"><i class="bi bi-geo-alt"></i> India</li>
            <li><a href="support.html#faq"><i class="bi bi-question-circle"></i> Help Center &amp; FAQ</a></li>
            <li><a href="support.html#safety"><i class="bi bi-shield-check"></i> Safety &amp; Trust</a></li>
            <li><a href="support.html#report"><i class="bi bi-flag"></i> Report a Problem</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>Legal</h4>
          <ul class="footer-links">
            <li><a href="support.html#privacy"><i class="bi bi-file-earmark-lock"></i> Privacy Policy</a></li>
            <li><a href="support.html#terms"><i class="bi bi-file-text"></i> Terms &amp; Conditions</a></li>
            <li><a href="support.html#cancellation"><i class="bi bi-x-circle"></i> Cancellation Policy</a></li>
            <li><a href="support.html#refund"><i class="bi bi-arrow-counterclockwise"></i> Refund Policy</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <span>© 2026 USELET. All Rights Reserved.</span>
        <span>Made for smarter sharing in India.</span>
      </div>
    </div>
  `;

  if (!document.getElementById("floating-support-tooltip")) {
    const floatWrap = document.createElement("div");
    floatWrap.id = "floating-support-tooltip";
    floatWrap.style.cssText = "position:fixed;bottom:40px;right:54px;z-index:90;";
    floatWrap.innerHTML = `
      <div class="uselet-support-tooltip" title="Connect with USELET">
        <span class="text">
          <svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" class="bi bi-send-fill" viewBox="0 0 16 16">
            <path d="M15.964.686a.5.5 0 0 0-.65-.65L.767 5.855H.766l-.452.18a.5.5 0 0 0-.082.887l.41.26.001.002 4.995 3.178 3.178 4.995.002.002.26.41a.5.5 0 0 0 .886-.083zm-1.833 1.89L6.637 10.07l-.215-.338a.5.5 0 0 0-.154-.154l-.338-.215 7.494-7.494 1.178-.471z"></path>
          </svg>
        </span>
        <a href="https://telegram.org" target="_blank" rel="noopener noreferrer" class="tooltip1" title="Telegram">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" class="bi bi-telegram" viewBox="0 0 16 16">
            <path d="M16 8A8 8 0 1 1 0 8a8 8 0 0 1 16 0M8.287 5.906q-1.168.486-4.666 2.01-.567.225-.595.442c-.03.243.275.339.69.47l.175.055c.408.133.958.288 1.243.294q.39.01.868-.32 3.269-2.206 3.374-2.23c.05-.012.12-.026.166.016s.042.12.037.141c-.03.129-1.227 1.241-1.846 1.817-.193.18-.33.307-.358.336a8 8 0 0 1-.188.186c-.38.366-.664.64.015 1.088.327.216.589.393.85.571.284.194.568.387.936.629q.14.092.27.187c.331.236.63.448.997.414.214-.02.435-.22.547-.82.265-1.417.786-4.486.906-5.751a1.4 1.4 0 0 0-.013-.315.34.34 0 0 0-.114-.217.53.53 0 0 0-.31-.093c-.3.005-.763.166-2.984 1.09"></path>
          </svg>
        </a>
        <a href="https://www.tiktok.com" target="_blank" rel="noopener noreferrer" class="tooltip2" title="TikTok">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" class="bi bi-tiktok" viewBox="0 0 16 16">
            <path d="M9 0h1.98c.144.715.54 1.617 1.235 2.512C12.895 3.389 13.797 4 15 4v2c-1.753 0-3.07-.814-4-1.829V11a5 5 0 1 1-5-5v2a3 3 0 1 0 3 3z"></path>
          </svg>
        </a>
        <a href="https://www.whatsapp.com" target="_blank" rel="noopener noreferrer" class="tooltip3" title="WhatsApp">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" class="bi bi-whatsapp" viewBox="0 0 16 16">
            <path d="M13.601 2.326A7.85 7.85 0 0 0 7.994 0C3.627 0 .068 3.558.064 7.926c0 1.399.366 2.76 1.057 3.965L0 16l4.204-1.102a7.9 7.9 0 0 0 3.79.965h.004c4.368 0 7.926-3.558 7.93-7.93A7.9 7.9 0 0 0 13.6 2.326zM7.994 14.521a6.6 6.6 0 0 1-3.356-.92l-.24-.144-2.494.654.666-2.433-.156-.251a6.56 6.56 0 0 1-1.007-3.505c0-3.626 2.957-6.584 6.591-6.584a6.56 6.56 0 0 1 4.66 1.931 6.56 6.56 0 0 1 1.928 4.66c-.004 3.639-2.961 6.592-6.592 6.592m3.615-4.934c-.197-.099-1.17-.578-1.353-.646-.182-.065-.315-.099-.445.099-.133.197-.513.646-.627.775-.114.133-.232.148-.43.05-.197-.1-.836-.308-1.592-.985-.59-.525-.985-1.175-1.103-1.372-.114-.198-.011-.304.088-.403.087-.088.197-.232.296-.346.1-.114.133-.198.198-.33.065-.134.034-.248-.015-.347-.05-.099-.445-1.076-.612-1.47-.16-.389-.323-.335-.445-.34-.114-.007-.247-.007-.38-.007a.73.73 0 0 0-.529.247c-.182.198-.691.677-.691 1.654s.71 1.916.81 2.049c.098.133 1.394 2.132 3.383 2.992.47.205.84.326 1.129.418.475.152.904.129 1.246.08.38-.058 1.171-.48 1.338-.943.164-.464.164-.86.114-.943-.049-.084-.182-.133-.38-.232"></path>
          </svg>
        </a>
        <a href="https://www.youtube.com" target="_blank" rel="noopener noreferrer" class="tooltip4" title="YouTube">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" class="bi bi-youtube" viewBox="0 0 16 16">
            <path d="M8.051 1.999h.089c.822.003 4.987.033 6.11.335a2.01 2.01 0 0 1 1.415 1.42c.101.38.172.883.22 1.402l.01.104.022.26.008.104c.065.914.073 1.77.074 1.957v.075c-.001.194-.01 1.108-.082 2.06l-.008.105-.009.104c-.05.572-.124 1.14-.235 1.558a2.01 2.01 0 0 1-1.415 1.42c-1.16.312-5.569.334-6.18.335h-.142c-.309 0-1.587-.006-2.927-.052l-.17-.006-.087-.004-.171-.007-.171-.007c-1.11-.049-2.167-.128-2.654-.26a2.01 2.01 0 0 1-1.415-1.419c-.111-.417-.185-.986-.235-1.558L.09 9.82l-.008-.104A31 31 0 0 1 0 7.68v-.123c.002-.215.01-.958.064-1.778l.007-.103.003-.052.008-.104.022-.26.01-.104c.048-.519.119-1.023.22-1.402a2.01 2.01 0 0 1 1.415-1.42c.487-.13 1.544-.21 2.654-.26l.17-.007.172-.006.086-.003.171-.007A100 100 0 0 1 7.858 2zM6.4 5.209v4.818l4.157-2.408z"></path>
          </svg>
        </a>
        <span class="tooltip9"></span>
      </div>
    `;
    document.body.appendChild(floatWrap);
  }
}
