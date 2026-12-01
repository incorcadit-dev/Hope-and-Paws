const form = document.querySelector(".login-form");
const errorText = document.querySelector(".login-form__error");
const submitButton = form.querySelector('[type="submit"]');
const buttonHtml = submitButton.innerHTML;

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorText.hidden = true;
  submitButton.disabled = true;
  submitButton.textContent = submitButton.dataset.loadingText;

  const nameInput = form.querySelector('[name="name"]');
  const body = {
    email: form.querySelector('[name="email"]').value,
    password: form.querySelector('[name="password"]').value,
  };
  const rememberInput = form.querySelector('[name="remember"]');
  if (rememberInput) {
    body.remember = rememberInput.checked;
  }
  if (nameInput) {
    body.name = nameInput.value;
  }

  try {
    await api(form.dataset.url, { method: "POST", body: body });
    window.location.href = "index.html";
  } catch (error) {
    errorText.textContent = error.message;
    errorText.hidden = false;
    submitButton.disabled = false;
    submitButton.innerHTML = buttonHtml;
  }
});
