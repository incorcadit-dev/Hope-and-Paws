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

document.querySelectorAll("form").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector('[type="submit"]');
    if (!button || button.getAttribute("aria-busy") === "true") return;

    button.setAttribute("aria-busy", "true");
    button.disabled = true;
    const label = button.dataset.loadingText;
    const text = [...button.childNodes].find(
      (node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim(),
    );
    if (label && text) text.textContent = ` ${label} `;
  });
});

document.querySelectorAll(".card__fav").forEach((button) => {
  button.addEventListener("click", () => {
    const isOn = button.getAttribute("aria-pressed") === "true";
    button.setAttribute("aria-pressed", String(!isOn));
    button.classList.remove("is-popping");
    void button.offsetWidth;
    button.classList.add("is-popping");
  });
});

document.querySelectorAll("[data-gallery]").forEach((gallery) => {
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
});

document.querySelectorAll(".filters").forEach((group) => {
  const buttons = [...group.querySelectorAll("[data-filter]")];
  const treats = document.querySelectorAll(".treat");

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const filter = button.dataset.filter;
      buttons.forEach((item) => {
        item.setAttribute("aria-pressed", String(item === button));
      });
      treats.forEach((treat) => {
        const visible =
          filter === "all" ||
          (filter === "fave" ? treat.hasAttribute("data-fave") : treat.dataset.category === filter);
        treat.hidden = !visible;
      });
    });
  });
});
