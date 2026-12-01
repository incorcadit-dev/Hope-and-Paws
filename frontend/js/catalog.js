const AVATAR_COLORS = ["gold", "blue", "peach", "lavender", "sage"];

function petCard(pet) {
  const photos = pet.photos
    .map((photo, index) => {
      const loading = index === 0 ? "eager" : "lazy";
      return `<img src="./assets/images/pets/${photo.src}" alt="${escapeHtml(photo.alt)}" width="900" loading="${loading}" />`;
    })
    .join("");

  const chips = pet.loves
    .map((love) => {
      return `
        <div class="card__chip">
          <span class="chip-icon chip-icon--${love.icon}" aria-hidden="true"></span>
          ${escapeHtml(love.short)}
        </div>`;
    })
    .join("");

  return `
    <article class="card" data-species="${pet.species}">
      <div class="card__photo card__photo--${pet.color} card__photo--gallery" data-gallery>
        <div class="card__gallery" tabindex="0" aria-label="Photos of ${pet.name}">${photos}</div>
        <div class="card__dots" aria-hidden="true"></div>
        <button type="button" class="card__fav" aria-pressed="${pet.is_favorite}" aria-label="Add ${pet.name} to favorites">
          <span class="card-icon card-icon--heart" aria-hidden="true"></span>
        </button>
      </div>
      <div class="card__main-content">
        <div>
          <div class="pet__info">
            <div class="pet__name">${escapeHtml(pet.name)}</div>
            <div class="pet__age">${escapeHtml(pet.age)}</div>
          </div>
          <div class="card__breed">${escapeHtml(pet.breed)}</div>
        </div>
        <div class="card__loves">
          <div class="card__chip-container">${chips}</div>
        </div>
        <a href="pet.html?pet=${pet.slug}" class="card__action">
          Meet ${escapeHtml(pet.name)} &amp; shop treats
          <span class="card__action-btn">
            <span class="card-icon card-icon--arrow" aria-hidden="true"></span>
          </span>
        </a>
      </div>
    </article>`;
}

async function loadPets() {
  const box = document.querySelector("#animals");
  let pets = [];
  try {
    pets = await api("/api/pets");
  } catch (error) {
    box.innerHTML = '<p class="fs-16 text-muted">Can\'t load the animals. Start the server: <b>uvicorn run:app --reload</b></p>';
    return;
  }
  box.innerHTML = pets.map(petCard).join("");

  box.querySelectorAll(".card").forEach((card, index) => {
    initGallery(card.querySelector("[data-gallery]"));
    initFavorite(card.querySelector(".card__fav"), pets[index].slug);
  });
  animateIn(box.querySelectorAll(".card"));
}

function setupNav() {
  const links = [...document.querySelectorAll(".nav__link")];
  const update = () => {
    let current = links[0];
    links.forEach((link) => {
      const section = document.querySelector(link.getAttribute("href"));
      if (section.getBoundingClientRect().top < window.innerHeight * 0.25) current = link;
    });
    links.forEach((link) => link.classList.toggle("nav__link--active", link === current));
  };
  window.addEventListener("scroll", update, { passive: true });
  update();
}

function setupFilters() {
  const buttons = document.querySelectorAll(".hero__filters .btn");
  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      buttons.forEach((item) => {
        item.classList.remove("btn--active", "text-white");
      });
      button.classList.add("btn--active", "text-white");

      const species = button.dataset.species;
      document.querySelectorAll("#animals .card").forEach((card) => {
        card.hidden = species !== "all" && card.dataset.species !== species;
      });
    });
  });
}

function leaderboardRow(person, index) {
  const topClass = index === 0 ? " leaderboard__row--top" : "";
  return `
    <li class="leaderboard__row${topClass}">
      <span class="leaderboard__avatar leaderboard__avatar--${AVATAR_COLORS[index]}" aria-hidden="true">${escapeHtml(person.initials)}</span>
      <div class="leaderboard__person">
        <p class="leaderboard__name">${escapeHtml(person.name)}</p>
        <p class="leaderboard__meta">
          ${person.treats} treats<span class="leaderboard__note"> · ${escapeHtml(person.note)}</span>
        </p>
      </div>
      <div class="leaderboard__spent">
        <div class="leaderboard__amount">
          <img src="./assets/icons/wag-coin.svg" alt="Wags" />
          ${formatNumber(person.spent)}
        </div>
      </div>
    </li>`;
}

async function loadLeaderboard() {
  const list = document.querySelector(".leaderboard");
  let data = null;
  try {
    data = await api("/api/leaderboard");
  } catch (error) {
    list.innerHTML = '<li class="leaderboard__empty">Can\'t load the leaderboard.</li>';
    return;
  }
  if (data.top.length > 0) {
    list.innerHTML = data.top.map(leaderboardRow).join("");
  } else {
    list.innerHTML = '<li class="leaderboard__empty">No treats bought this month yet. Be the first!</li>';
  }
  document.querySelector(".your-rank").hidden = false;

  const message = document.querySelector(".your-rank__message p");
  if (data.me === null) {
    message.textContent = "Sign in to see how many Wags you've spent this month.";
  } else if (data.me.in_top) {
    message.textContent = `You've spent ${formatNumber(data.me.spent)} Wags this month. You're in the top 5.`;
  } else {
    message.textContent = `You've spent ${formatNumber(data.me.spent)} Wags this month. Spend ${formatNumber(data.me.to_top)} more to reach the top 5.`;
  }
}

setupFilters();
setupNav();
headerReady.then(async () => {
  await Promise.all([loadPets(), loadLeaderboard()]);
  scrollToHash();
});
