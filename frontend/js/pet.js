const params = new URLSearchParams(window.location.search);
const slug = params.get("pet") || "luna";
const COIN = '<img src="./assets/icons/wag-coin.svg" alt="" />';
const HEART = '<span class="button__icon button__icon--heart" aria-hidden="true"></span>';

let pet = null;
let currentFilter = "all";

function heroHtml() {
  const photos = pet.photos
    .map((photo, index) => {
      const loading = index === 0 ? "eager" : "lazy";
      return `<img src="./assets/images/pets/${photo.src}" alt="${escapeHtml(photo.alt)}" loading="${loading}" />`;
    })
    .join("");

  const loves = pet.loves
    .map((love) => {
      return `<li class="pref"><span class="chip-icon chip-icon--${love.icon}" aria-hidden="true"></span>${escapeHtml(love.long)}</li>`;
    })
    .join("");

  return `
    <section class="pet-hero">
      <div class="pet-hero__photo" data-gallery>
        <div class="card__gallery" tabindex="0" aria-label="Photos of ${escapeHtml(pet.name)}">${photos}</div>
        <div class="card__dots" aria-hidden="true"></div>
        <button type="button" class="card__fav pet-hero__fav" aria-label="Add ${escapeHtml(pet.name)} to favorites" aria-pressed="${pet.is_favorite}">
          <span class="card-icon card-icon--heart" aria-hidden="true"></span>
        </button>
      </div>
      <div class="pet-hero__info">
        <h1 class="pet-hero__title">Hi, I'm ${escapeHtml(pet.name)}.</h1>
        <p class="pet-hero__meta">${escapeHtml(pet.breed)}, ${escapeHtml(pet.age)}. Looking for a sponsor.</p>
        <p class="pet-hero__text">${escapeHtml(pet.intro)}</p>
        <div class="pet-hero__loves">
          <p class="label">What ${escapeHtml(pet.name)} loves</p>
          <ul class="prefs">${loves}</ul>
        </div>
        <div class="pet-hero__actions">
          <a href="#sponsor" class="button button--primary pet-hero__sponsor">Sponsor ${escapeHtml(pet.name)} ${HEART}</a>
          <p class="fs-13 text-muted">Monthly sponsorship · cancel anytime</p>
        </div>
      </div>
    </section>`;
}

function momentPhoto(index) {
  const photo = pet.photos[(index + 1) % pet.photos.length];
  return `<img src="./assets/images/pets/${photo.src}" alt="${escapeHtml(photo.alt)}" loading="lazy" />`;
}

function storyHtml() {
  const facts = pet.facts
    .map((fact) => {
      return `<li class="fact"><span class="fact__icon" aria-hidden="true"><span class="card-icon card-icon--check"></span></span>${escapeHtml(fact)}</li>`;
    })
    .join("");

  const paragraphs = pet.story.map((text) => `<p>${escapeHtml(text)}</p>`).join("");

  const moments = pet.moments
    .map((moment, index) => {
      return `
        <li class="moment">
          <div class="moment__photo tile--${moment.color}">${momentPhoto(index)}</div>
          <div class="moment__caption">
            <p class="moment__title">${escapeHtml(moment.title)}</p>
            <p class="moment__meta">${escapeHtml(moment.meta)}</p>
          </div>
        </li>`;
    })
    .join("");

  return `
    <section class="story">
      <div class="story__intro">
        <h2 class="section-title">How ${escapeHtml(pet.name)} came to us</h2>
        <ul class="facts">${facts}</ul>
      </div>
      <div class="story__body">
        <div class="story__text">${paragraphs}</div>
        <ol class="moments">${moments}</ol>
        <div class="loves-strip">
          <span class="loves-strip__icon" aria-hidden="true"><span class="card-icon card-icon--heart"></span></span>
          <div class="loves-strip__text">
            <p class="label">I really love</p>
            <p class="fs-15 fw-bold">${escapeHtml(pet.really_loves)}</p>
          </div>
        </div>
      </div>
    </section>`;
}

function shopHtml() {
  return `
    <section class="shop" id="treats">
      <div class="shop__head">
        <div class="shop__heading">
          <h2 class="section-title">Treats ${escapeHtml(pet.name)} loves</h2>
        </div>
        <div class="filters" role="group" aria-label="Filter treats">
          <button type="button" class="filter" data-filter="all" aria-pressed="true">All</button>
          <button type="button" class="filter" data-filter="fave" aria-pressed="false">Favorites</button>
          <button type="button" class="filter" data-filter="food" aria-pressed="false">Food</button>
          <button type="button" class="filter" data-filter="toy" aria-pressed="false">Toys</button>
          <button type="button" class="filter" data-filter="comfort" aria-pressed="false">Comfort</button>
        </div>
      </div>
      <ul class="treats"></ul>
    </section>`;
}

function sponsorHtml() {
  return `
    <section class="sponsor" id="sponsor">
      <div class="sponsor__band">
        <div class="sponsor__text">
          <h2 class="section-title">Sponsor ${escapeHtml(pet.name)}</h2>
          <p class="sponsor__desc">Sponsors get a monthly photo update and a note from the shelter about ${escapeHtml(pet.name)}.</p>
          <div class="progress">
            <div class="progress__label">
              <span class="progress__count"></span>
              <span class="progress__percent text-coral-deep tnum"></span>
            </div>
            <div class="progress__bar" role="progressbar" aria-label="Monthly sponsors" aria-valuemin="0">
              <div class="progress__fill"></div>
            </div>
          </div>
        </div>
        <div class="sponsor__action">
          <button type="button" class="button button--primary sponsor__button"></button>
          <p class="fs-13 text-soft">Monthly sponsorship · cancel anytime</p>
        </div>
      </div>
    </section>`;
}

function treatButton(treat) {
  if (treat.gifted) {
    return '<span class="treat__btn treat__btn--gifted"><span class="card-icon card-icon--check" aria-hidden="true"></span>Gifted</span>';
  }
  if (currentUser.logged_in && currentUser.wags < treat.price) {
    const need = treat.price - currentUser.wags;
    return `<button type="button" class="treat__btn treat__btn--locked" disabled><span class="card-icon card-icon--lock" aria-hidden="true"></span>Need ${formatNumber(need)} more</button>`;
  }
  return `<button type="button" class="treat__btn" data-buy="${treat.id}">Buy</button>`;
}

function treatHtml(treat) {
  const locked = currentUser.logged_in && !treat.gifted && currentUser.wags < treat.price;
  const priceClass = locked ? "treat__price treat__price--locked" : "treat__price";
  const fave = treat.is_fave ? " data-fave" : "";
  const badge = treat.is_fave
    ? `<span class="treat__badge"><span class="card-icon card-icon--heart" aria-hidden="true"></span>${escapeHtml(pet.name)}'s fave</span>`
    : "";
  const category = treat.category.charAt(0).toUpperCase() + treat.category.slice(1);

  return `
    <li class="treat" data-category="${treat.category}"${fave}>
      <div class="treat__tile tile--${treat.color}">
        <img class="treat__img" src="./assets/images/treats/${treat.photo}" alt="${escapeHtml(treat.name)}" loading="lazy" />
        ${badge}
      </div>
      <div class="treat__info">
        <p class="treat__category">${category}</p>
        <h3 class="treat__name">${escapeHtml(treat.name)}</h3>
        <p class="treat__desc">${escapeHtml(treat.description)}</p>
      </div>
      <div class="treat__buy">
        <p class="${priceClass}">${COIN}<span class="tnum">${formatNumber(treat.price)}</span><span class="visually-hidden">wags</span></p>
        ${treatButton(treat)}
      </div>
    </li>`;
}

function showTreats() {
  const list = document.querySelector(".treats");
  list.innerHTML = pet.treats.map(treatHtml).join("");
  applyFilter();

  list.querySelectorAll("[data-buy]").forEach((button) => {
    button.addEventListener("click", () => buyTreat(Number(button.dataset.buy), button));
  });
}

function applyFilter() {
  document.querySelectorAll(".filters [data-filter]").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.filter === currentFilter));
  });
  document.querySelectorAll(".treat").forEach((item) => {
    let visible = true;
    if (currentFilter === "fave") {
      visible = item.hasAttribute("data-fave");
    } else if (currentFilter !== "all") {
      visible = item.dataset.category === currentFilter;
    }
    item.hidden = !visible;
  });
}

async function buyTreat(treatId, button) {
  if (!currentUser.logged_in) {
    window.location.href = "login.html";
    return;
  }
  button.disabled = true;
  try {
    const data = await api(`/api/pets/${slug}/treats/${treatId}/buy`, { method: "POST" });
    showBalance(data.wags);
    pet.treats.find((treat) => treat.id === treatId).gifted = true;
    showTreats();
  } catch (error) {
    alert(error.message);
    button.disabled = false;
  }
}

function showSponsors() {
  const percent = Math.min(100, Math.round((pet.sponsors / pet.sponsors_goal) * 100));
  document.querySelector(".sponsor .section-title").textContent = pet.is_sponsor ? `You sponsor ${pet.name}` : `Sponsor ${pet.name}`;
  document.querySelector(".progress__count").textContent = `${pet.sponsors} of ${pet.sponsors_goal} monthly sponsors`;
  document.querySelector(".progress__percent").textContent = `${percent}%`;
  document.querySelector(".progress__fill").style.width = `${percent}%`;

  const bar = document.querySelector(".progress__bar");
  bar.setAttribute("aria-valuemax", pet.sponsors_goal);
  bar.setAttribute("aria-valuenow", pet.sponsors);

  const button = document.querySelector(".sponsor__button");
  if (pet.is_sponsor) {
    button.textContent = "Cancel sponsorship";
  } else {
    button.innerHTML = `Sponsor ${escapeHtml(pet.name)} ${HEART}`;
  }
}

async function sponsorPet() {
  if (!currentUser.logged_in) {
    window.location.href = "login.html";
    return;
  }
  const question = pet.is_sponsor ? `Stop sponsoring ${pet.name}?` : `Become a monthly sponsor of ${pet.name}?`;
  if (!confirm(question)) return;
  const button = document.querySelector(".sponsor__button");
  button.disabled = true;
  try {
    const data = await api(`/api/pets/${slug}/sponsor`, { method: "POST" });
    pet.sponsors = data.sponsors;
    pet.is_sponsor = data.is_sponsor;
    showSponsors();
  } catch (error) {
    alert(error.message);
  }
  button.disabled = false;
}

async function loadPet() {
  const main = document.querySelector("#pet-page");
  try {
    pet = await api(`/api/pets/${slug}`);
  } catch (error) {
    const title = error.message === "Pet not found" ? "Pet not found" : "Can't reach the server";
    main.innerHTML = '<section class="shop"><h1 class="section-title">' + title + '</h1><a href="index.html" class="back-link fs-13 fw-bold">All animals</a></section>';
    return;
  }

  document.title = `${pet.name} · Hope & Paws`;
  main.innerHTML = heroHtml() + storyHtml() + shopHtml() + sponsorHtml();

  initGallery(main.querySelector("[data-gallery]"));
  initFavorite(main.querySelector(".pet-hero__fav"), slug);

  document.querySelectorAll(".filters [data-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      currentFilter = button.dataset.filter;
      applyFilter();
    });
  });
  document.querySelector(".sponsor__button").addEventListener("click", sponsorPet);

  showTreats();
  showSponsors();
  animateIn(main.querySelectorAll(".pet-hero, .story, .shop__head, .sponsor__band"), 0);
  animateIn(main.querySelectorAll(".treat"));
  scrollToHash();
}

document.addEventListener("balancechange", () => {
  if (pet) showTreats();
});

headerReady.then(loadPet);
