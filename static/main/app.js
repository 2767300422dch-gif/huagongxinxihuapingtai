const phonePattern = /^1\d{10}$/;
const passwordPattern = /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{6,10}$/;
const usernamePattern = /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{5,10}$/;
const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const captchaPattern = /^[A-Za-z0-9]{6}$/;

function randomCaptcha(length = 6) {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789abcdefghijkmnpqrstuvwxyz";
  let result = "";
  for (let i = 0; i < length; i += 1) {
    result += chars[Math.floor(Math.random() * chars.length)];
  }
  return result;
}

function setError(form, name, message) {
  const errorNode = form.querySelector(`[data-error-for="${name}"]`);
  const input = form.querySelector(`[name="${name}"]`);
  if (errorNode) {
    errorNode.textContent = message || "";
  }
  if (input) {
    input.classList.toggle("is-invalid", Boolean(message));
  }
}

function validateLoginField(name, value, currentCaptcha) {
  if (name === "phone") {
    if (!value.trim()) return "请输入手机号";
    if (!phonePattern.test(value.trim())) return "手机号需为 11 位数字";
  }

  if (name === "password") {
    if (!value.trim()) return "请输入密码";
    if (!passwordPattern.test(value.trim())) return "密码需为 6-10 位数字和字母组合";
  }

  if (name === "captcha") {
    if (!value.trim()) return "请输入验证码";
    if (!captchaPattern.test(value.trim())) return "验证码需为 6 位数字和字母组合";
    if (currentCaptcha && value.trim().toLowerCase() !== currentCaptcha.toLowerCase()) {
      return "验证码输入不正确";
    }
  }

  return "";
}

function validateRegisterField(name, value) {
  if (name === "username") {
    if (!value.trim()) return "请输入用户名";
    if (!usernamePattern.test(value.trim())) return "用户名需为 5-10 位数字和字母组合";
  }

  if (name === "password") {
    if (!value.trim()) return "请输入密码";
    if (!passwordPattern.test(value.trim())) return "密码需为 6-10 位数字和字母组合";
  }

  if (name === "phone") {
    if (!value.trim()) return "请输入手机号";
    if (!phonePattern.test(value.trim())) return "手机号需为 11 位数字";
  }

  if (name === "email") {
    if (!value.trim()) return "请输入邮箱";
    if (!emailPattern.test(value.trim())) return "邮箱格式不正确";
  }

  return "";
}

function initLoginPage() {
  const form = document.getElementById("loginForm");
  if (!form) return;

  const captchaNode = document.getElementById("captchaCode");
  const refreshButton = document.getElementById("refreshCaptcha");
  const latestRegister = JSON.parse(localStorage.getItem("hgLatestRegister") || "{}");
  let currentCaptcha = "";

  function renderCaptcha() {
    currentCaptcha = randomCaptcha(6);
    captchaNode.textContent = currentCaptcha;
  }

  if (latestRegister.phone) {
    const phoneInput = document.getElementById("loginPhone");
    if (phoneInput && !phoneInput.value.trim()) phoneInput.value = latestRegister.phone;
  }

  renderCaptcha();

  refreshButton.addEventListener("click", renderCaptcha);

  ["phone", "password", "captcha"].forEach((fieldName) => {
    const input = form.querySelector(`[name="${fieldName}"]`);
    if (!input) return;
    input.addEventListener("blur", () => {
      const message = validateLoginField(fieldName, input.value, currentCaptcha);
      setError(form, fieldName, message);
    });
    input.addEventListener("input", () => {
      if (input.classList.contains("is-invalid")) {
        const message = validateLoginField(fieldName, input.value, currentCaptcha);
        setError(form, fieldName, message);
      }
    });
  });

  form.addEventListener("submit", (event) => {
    const values = {
      phone: form.phone.value,
      password: form.password.value,
      captcha: form.captcha.value
    };

    const messages = Object.entries(values).map(([key, value]) => {
      const message = validateLoginField(key, value, currentCaptcha);
      setError(form, key, message);
      return message;
    });

    if (messages.some(Boolean)) {
      event.preventDefault();
      return;
    }

    localStorage.setItem("hgLoginPhone", values.phone.trim());
  });
}

function initRegisterPage() {
  const form = document.getElementById("registerForm");
  if (!form) return;

  ["username", "password", "phone", "email"].forEach((fieldName) => {
    const input = form.querySelector(`[name="${fieldName}"]`);
    if (!input) return;
    input.addEventListener("blur", () => {
      const message = validateRegisterField(fieldName, input.value);
      setError(form, fieldName, message);
    });
    input.addEventListener("input", () => {
      if (input.classList.contains("is-invalid")) {
        const message = validateRegisterField(fieldName, input.value);
        setError(form, fieldName, message);
      }
    });
  });

  form.addEventListener("submit", (event) => {
    const values = {
      username: form.username.value.trim(),
      password: form.password.value.trim(),
      phone: form.phone.value.trim(),
      email: form.email.value.trim()
    };

    const messages = Object.entries(values).map(([key, value]) => {
      const message = validateRegisterField(key, value);
      setError(form, key, message);
      return message;
    });

    if (messages.some(Boolean)) {
      event.preventDefault();
      return;
    }

    localStorage.setItem("hgLatestRegister", JSON.stringify(values));
  });
}

initLoginPage();
initRegisterPage();
