from flask import Blueprint, abort, redirect, render_template, request, url_for
import pymysql

from core.auth import (
    fetch_platform_user_by_mobile,
    clear_current_user_session,
    get_current_role_names,
    get_current_user,
    increase_platform_failed_login,
    login_required,
    password_pattern,
    phone_pattern,
    sanitize_next_url,
    set_current_user_session,
    update_platform_login_audit,
    verify_platform_password,
)
from core.module_registry import get_accessible_modules, get_module, user_can_access


platform_bp = Blueprint("platform", __name__)


def _render_login(form_phone: str = "", login_error: str = "", next_url: str = ""):
    return render_template(
        "main/index.html",
        next_url=next_url,
        form_phone=form_phone,
        login_error=login_error,
    )


@platform_bp.route("/")
def login_view():
    next_url = sanitize_next_url(request.args.get("next"))
    if get_current_user():
        return redirect(next_url or url_for("platform.dashboard"))
    return _render_login(next_url=next_url)


@platform_bp.route("/register")
def register_view():
    return render_template("main/register.html")


@platform_bp.route("/login", methods=["POST"])
def login_submit():
    phone = (request.form.get("phone") or "").strip()
    password = (request.form.get("password") or "").strip()
    next_url = sanitize_next_url(request.form.get("next"))

    if not phone_pattern.fullmatch(phone):
        return _render_login(form_phone=phone, next_url=next_url, login_error="请输入正确的 11 位手机号。")

    if not password_pattern.fullmatch(password):
        return _render_login(
            form_phone=phone,
            next_url=next_url,
            login_error="密码格式不正确，请输入 6-10 位且同时包含数字和字母的密码。",
        )

    try:
        user = fetch_platform_user_by_mobile(phone)
    except pymysql.MySQLError:
        return _render_login(
            form_phone=phone,
            next_url=next_url,
            login_error="平台数据库暂时不可用，请先确认 MySQL 服务已启动。",
        )

    if not user:
        return _render_login(form_phone=phone, next_url=next_url, login_error="该手机号未开通平台账号。")

    if user.get("account_status") != "active":
        return _render_login(form_phone=phone, next_url=next_url, login_error="当前账号已停用，请联系管理员。")

    if not verify_platform_password(password, user.get("password_hash")):
        try:
            increase_platform_failed_login(user["id"])
        except pymysql.MySQLError:
            pass
        return _render_login(form_phone=phone, next_url=next_url, login_error="手机号或密码不正确。")

    try:
        set_current_user_session(user)
    except pymysql.MySQLError:
        clear_current_user_session()
        return _render_login(
            form_phone=phone,
            next_url=next_url,
            login_error="平台数据库暂时不可用，请先确认 MySQL 服务已启动。",
        )

    try:
        update_platform_login_audit(user["id"])
    except pymysql.MySQLError:
        pass
    return redirect(next_url or url_for("platform.dashboard"))


@platform_bp.route("/register/submit", methods=["POST"])
def register_submit():
    return render_template("main/register.html", register_success=True)


@platform_bp.route("/dashboard")
@login_required
def dashboard():
    current_user = get_current_user() or {}
    modules = get_accessible_modules(current_user.get("role_codes", []))
    return render_template(
        "main/dashboard.html",
        current_user=current_user,
        current_role_names=get_current_role_names(),
        available_modules=modules,
    )


@platform_bp.route("/logout")
def logout():
    clear_current_user_session()
    return redirect(url_for("platform.login_view"))


@platform_bp.route("/module/<slug>")
@login_required
def module_placeholder(slug: str):
    current_user = get_current_user() or {}
    module = get_module(slug)
    if module is None:
        abort(404)
    if not user_can_access(module, current_user.get("role_codes", [])):
        abort(403)
    return render_template("main/module_placeholder.html", module=module)
