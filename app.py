import sys

from flask import Flask, abort, request, url_for

from core.auth import get_current_role_names, get_current_user, is_logged_in, redirect_to_login
from core.config import get_settings
from core.module_registry import get_accessible_modules, get_module, resolve_module_by_path, user_can_access
from core.paths import ensure_runtime_layout

try:
    from modules.anquanhuaxiang import portrait_bp
    from modules.contract_review import contract_review_bp
    from modules.inspect_center import inspect_center_bp
    from modules.micro_classroom import micro_classroom_bp
    from modules.platform import platform_bp
    from modules.risk_report_system import risk_report_bp
    from modules.training_agent_matrix import training_agent_matrix_bp
except ModuleNotFoundError as exc:
    missing_name = exc.name or "unknown"
    install_cmd = f'"{sys.executable}" -m pip install -r requirements.txt'
    message = (
        "\n[Huagong Platform Startup Error]\n"
        f"Missing dependency: {missing_name}\n"
        f"Current Python: {sys.executable}\n\n"
        "Run this in the project folder:\n"
        f"{install_cmd}\n"
    )
    raise SystemExit(message) from exc


PUBLIC_PATHS = {"/", "/login", "/register", "/register/submit"}


def create_application() -> Flask:
    settings = get_settings()
    ensure_runtime_layout()

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["PROJECT_ROOT"] = str(settings.project_root)
    app.config["RUNTIME_DIR"] = str(settings.runtime_dir)

    app.register_blueprint(platform_bp)
    app.register_blueprint(portrait_bp, url_prefix="/portrait")
    app.register_blueprint(risk_report_bp)
    app.register_blueprint(contract_review_bp, url_prefix="/contract-review")
    app.register_blueprint(inspect_center_bp, url_prefix="/inspect")
    app.register_blueprint(micro_classroom_bp, url_prefix="/micro-classroom")
    app.register_blueprint(training_agent_matrix_bp, url_prefix="/training-agent-matrix")

    @app.before_request
    def protect_routes():
        path = request.path or "/"
        if path.startswith("/static/") or path == "/favicon.ico":
            return None
        if path in PUBLIC_PATHS:
            return None

        current_user = get_current_user()
        module = resolve_module_by_path(path)

        if path == "/dashboard":
            if not current_user:
                return redirect_to_login(path)
            return None

        if path.startswith("/module/"):
            if not current_user:
                return redirect_to_login(path)
            slug = path.removeprefix("/module/").split("/", 1)[0]
            target_module = get_module(slug)
            if target_module is None:
                abort(404)
            if not user_can_access(target_module, current_user.get("role_codes", [])):
                abort(403)
            return None

        if module is None:
            return None

        if not current_user:
            return redirect_to_login(path)
        if not user_can_access(module, current_user.get("role_codes", [])):
            abort(403)
        return None

    @app.context_processor
    def inject_common_context():
        current_user = get_current_user()
        role_codes = current_user.get("role_codes", []) if current_user else []
        modules = get_accessible_modules(role_codes)

        def build_module_entry_url(module):
            if module.entry_endpoint == "platform.module_placeholder":
                return url_for(module.entry_endpoint, slug=module.slug)
            return url_for(module.entry_endpoint)

        module_entry_urls = {
            f"{module.slug.replace('-', '_')}_entry_url": build_module_entry_url(module)
            for module in modules
        }
        return {
            **module_entry_urls,
            "current_user": current_user,
            "current_role_names": get_current_role_names(),
            "available_modules": modules,
            "platform_display_name": (current_user or {}).get("display_name", ""),
            "platform_org_name": (current_user or {}).get("org_name", ""),
            "platform_role_names": get_current_role_names(),
            "is_platform_logged_in": is_logged_in(),
        }

    return app


application = create_application()


if __name__ == "__main__":
    settings = get_settings()
    application.run(host=settings.app_host, port=settings.app_port, debug=False, use_reloader=False)
