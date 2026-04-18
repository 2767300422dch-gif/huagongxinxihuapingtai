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
    if (!phonePattern.test(value.trim())) return "手机号需为11位数字";
  }

  if (name === "password") {
    if (!value.trim()) return "请输入密码";
    if (!passwordPattern.test(value.trim())) return "密码需为6-10位数字和字母组合";
  }

  if (name === "captcha") {
    if (!value.trim()) return "请输入验证码";
    if (!captchaPattern.test(value.trim())) return "验证码需为6位数字和字母组合";
    if (currentCaptcha && value.trim().toLowerCase() !== currentCaptcha.toLowerCase()) {
      return "验证码输入不正确";
    }
  }

  return "";
}

function validateRegisterField(name, value) {
  if (name === "username") {
    if (!value.trim()) return "请输入用户名";
    if (!usernamePattern.test(value.trim())) return "用户名需为5-10位数字和字母组合";
  }

  if (name === "password") {
    if (!value.trim()) return "请输入密码";
    if (!passwordPattern.test(value.trim())) return "密码需为6-10位数字和字母组合";
  }

  if (name === "phone") {
    if (!value.trim()) return "请输入手机号";
    if (!phonePattern.test(value.trim())) return "手机号需为11位数字";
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
    phoneInput.value = latestRegister.phone;
  }

  renderCaptcha();

  refreshButton.addEventListener("click", renderCaptcha);

  ["phone", "password", "captcha"].forEach((fieldName) => {
    const input = form.querySelector(`[name="${fieldName}"]`);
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
    event.preventDefault();

    const values = {
      phone: form.phone.value,
      password: form.password.value,
      captcha: form.captcha.value
    };

    Object.entries(values).forEach(([key, value]) => {
      setError(form, key, validateLoginField(key, value, currentCaptcha));
    });

    localStorage.setItem("hgLoginPhone", values.phone.trim());
    window.location.href = "dashboard.html";
  });
}

function initRegisterPage() {
  const form = document.getElementById("registerForm");
  if (!form) return;

  ["username", "password", "phone", "email"].forEach((fieldName) => {
    const input = form.querySelector(`[name="${fieldName}"]`);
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
    event.preventDefault();

    const values = {
      username: form.username.value.trim(),
      password: form.password.value.trim(),
      phone: form.phone.value.trim(),
      email: form.email.value.trim()
    };

    Object.entries(values).forEach(([key, value]) => {
      setError(form, key, validateRegisterField(key, value));
    });

    localStorage.setItem("hgLatestRegister", JSON.stringify(values));
    window.location.href = "index.html";
  });
}

initLoginPage();
initRegisterPage();
