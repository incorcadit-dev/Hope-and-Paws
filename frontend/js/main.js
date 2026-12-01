let currentUser = { logged_in: false };

const API_HOST = window.location.hostname || "127.0.0.1";
const API_URL = window.location.port === "8000" ? "" : `http://${API_HOST}:8000`;

async function api(url, options = {}) {
  const response = await fetch(API_URL + url, {
    method: options.method || "GET",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  if (response.status === 401) {
    window.location.href = "login.html";
    return new Promise(() => {});
  }
  const data = await response.json().catch(() => ({ detail: "Something went wrong. Please try again" }));
  if (!response.ok) {
    if (typeof data.detail === "string") {
      throw new Error(data.detail);
    }
    throw new Error("Please check the form and try again");
  }
  return data;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

// Cards load after the page, so the browser misses the #anchor on its own
function scrollToHash() {
  const target = window.location.hash && document.getElementById(window.location.hash.slice(1));
  if (target) target.scrollIntoView({ behavior: "instant" });
}

function formatNumber(number) {
  return number.toLocaleString("en-US");
}

function showBalance(wags) {
  currentUser.wags = wags;
  document.querySelectorAll(".balance-number").forEach((item) => {
    item.textContent = formatNumber(wags);
  });
  document.dispatchEvent(new Event("balancechange"));
}

async function loadHeader() {
  try {
    currentUser = await api("/api/me");
  } catch (error) {
    currentUser = { logged_in: false };
  }
  const accountBox = document.querySelector(".acc__info");
  if (!accountBox) return;

  if (!currentUser.logged_in) {
    accountBox.innerHTML = '<a href="login.html" class="back-link fs-13 fw-bold">Sign in</a>';
    return;
  }

  showBalance(currentUser.wags);
  accountBox.querySelector(".profile-content").hidden = false;

  accountBox.querySelector(".balance__plus-button").addEventListener("click", async () => {
    try {
      const data = await api("/api/me/wags", { method: "POST" });
      showBalance(data.wags);
    } catch (error) {
      alert(error.message);
    }
  });

  const avatar = accountBox.querySelector(".avatar");
  avatar.textContent = currentUser.initials || "?";
  avatar.addEventListener("click", async () => {
    if (!confirm("Log out of Hope & Paws?")) return;
    try {
      await api("/api/logout", { method: "POST" });
      window.location.href = "index.html";
    } catch (error) {
      alert(error.message);
    }
  });
}

function initGallery(gallery) {
  const track = gallery.querySelector(".card__gallery");
  const dots = gallery.querySelector(".card__dots");
  const slides = [...track.children];
  if (slides.length < 2) return;

  dots.removeAttribute("aria-hidden");
  const buttons = slides.map((slide, index) => {
    const dot = document.createElement("button");
    dot.type = "button";
    dot.className = "card__dot";
    dot.setAttribute("aria-label", `Photo ${index + 1} of ${slides.length}`);
    dot.addEventListener("click", () => {
      track.scrollTo({ left: slide.offsetLeft });
    });
    dots.append(dot);
    return dot;
  });

  const update = () => {
    const current = Math.round(track.scrollLeft / track.clientWidth);
    buttons.forEach((dot, index) => {
      dot.setAttribute("aria-current", String(index === current));
    });
  };
  track.addEventListener("scroll", update, { passive: true });
  track.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    const step = event.key === "ArrowRight" ? 1 : -1;
    track.scrollBy({ left: step * track.clientWidth });
  });
  update();
}

function initFavorite(button, slug) {
  button.addEventListener("click", async () => {
    if (!currentUser.logged_in) {
      window.location.href = "login.html";
      return;
    }
    let data = null;
    button.disabled = true;
    try {
      data = await api(`/api/pets/${slug}/favorite`, { method: "POST" });
    } catch (error) {
      alert(error.message);
      return;
    } finally {
      button.disabled = false;
    }
    button.setAttribute("aria-pressed", String(data.is_favorite));
    button.classList.remove("is-popping");
    void button.offsetWidth;
    button.classList.add("is-popping");
  });
}

document.querySelectorAll("[data-toggle-password]").forEach((button) => {
  const input = document.getElementById(button.dataset.togglePassword);
  if (!input) return;

  button.addEventListener("click", () => {
    const isHidden = input.type === "password";
    input.type = isHidden ? "text" : "password";
    button.setAttribute("aria-pressed", String(isHidden));
    button.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
  });
});

document.querySelectorAll(".footer__newsletter").forEach((form) => {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = form.querySelector("input");
    try {
      await api("/api/subscribe", { method: "POST", body: { email: input.value } });
      input.value = "";
      input.placeholder = "You are subscribed";
    } catch (error) {
      alert(error.message);
    }
  });
});

const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const revealObserver =
  "IntersectionObserver" in window && !reduceMotion
    ? new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            entry.target.classList.add("is-visible");
            revealObserver.unobserve(entry.target);
          });
        },
        { rootMargin: "0px 0px -8% 0px" },
      )
    : null;

function animateIn(elements, step = 80) {
  if (!revealObserver) return;
  [...elements].forEach((element, index) => {
    element.classList.add("reveal");
    element.style.setProperty("--reveal-delay", `${(index % 4) * step}ms`);
    revealObserver.observe(element);
  });
}

animateIn(
  document.querySelectorAll(
    ".hero, .instruction-section__card, .top-spenders__head, .leaderboard, .your-rank, .footer__card, .login-hero, .login-form",
  ),
  0,
);

const headerReady = loadHeader();
