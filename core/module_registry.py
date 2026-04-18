from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleDefinition:
    slug: str
    name: str
    code: str
    tag: str
    description: str
    url_prefix: str
    entry_endpoint: str
    order_no: int
    required_roles: tuple[str, ...] = ()
    enabled: bool = True
    protected_prefixes: tuple[str, ...] = ()


MODULES: tuple[ModuleDefinition, ...] = (
    ModuleDefinition(
        slug="risk-report",
        name="AI智能化园区风险管控报告编制系统",
        code="RISK REPORT",
        tag="AI 智能报告",
        description="面向园区、工贸、化工等场景，提供模板化、智能化的风险管控报告编制入口。",
        url_prefix="/risk-report",
        entry_endpoint="risk_report.index",
        order_no=1,
        protected_prefixes=("/risk-report", "/product/", "/project/", "/report/", "/uploads/"),
    ),
    ModuleDefinition(
        slug="contract-review",
        name="合同审核评估系统",
        code="CONTRACT REVIEW",
        tag="合同审核",
        description="面向合同管理、条款梳理、风险提示与续签跟踪的综合业务入口。",
        url_prefix="/contract-review",
        entry_endpoint="contract_review.index",
        order_no=2,
        protected_prefixes=("/contract-review",),
    ),
    ModuleDefinition(
        slug="portrait",
        name="企业安全画像",
        code="SAFETY PORTRAIT",
        tag="安全画像",
        description="支持 Excel 导入、模板下载与企业安全画像结果分析。",
        url_prefix="/portrait",
        entry_endpoint="portrait.index",
        order_no=3,
        protected_prefixes=("/portrait",),
    ),
    ModuleDefinition(
        slug="micro-classroom",
        name="华工微课堂",
        code="MICRO CLASSROOM",
        tag="知识培训",
        description="统一展示课程资源、知识内容与培训入口，作为轻量化知识服务中心。",
        url_prefix="/micro-classroom",
        entry_endpoint="micro_classroom.index",
        order_no=4,
        protected_prefixes=("/micro-classroom",),
    ),
    ModuleDefinition(
        slug="training-agent-matrix",
        name="安全培训课程开发",
        code="SAFETY COURSE DEVELOPMENT",
        tag="课程开发",
        description="集中展示安全培训课程开发相关智能体入口与外部工具链接。",
        url_prefix="/training-agent-matrix",
        entry_endpoint="training_agent_matrix.index",
        order_no=5,
        protected_prefixes=("/training-agent-matrix",),
    ),
    ModuleDefinition(
        slug="inspect",
        name="检查报告中心",
        code="INSPECT CENTER",
        tag="检查报告",
        description="支持检查老师上传日报告，项目经理按项目部管理，公司高层汇总查看。",
        url_prefix="/inspect",
        entry_endpoint="inspect_center.index",
        order_no=6,
        required_roles=(
            "inspection_teacher",
            "project_manager",
            "company_executive",
            "platform_super_admin",
            "platform_sys_admin",
        ),
        protected_prefixes=("/inspect",),
    ),
)


MODULE_BY_SLUG = {module.slug: module for module in MODULES}


def get_enabled_modules() -> list[ModuleDefinition]:
    return [module for module in MODULES if module.enabled]


def get_module(slug: str) -> ModuleDefinition | None:
    module = MODULE_BY_SLUG.get(slug)
    if module and module.enabled:
        return module
    return None


def user_can_access(module: ModuleDefinition, role_codes: list[str] | tuple[str, ...]) -> bool:
    if not module.required_roles:
        return True
    return bool(set(role_codes).intersection(module.required_roles))


def get_accessible_modules(role_codes: list[str] | tuple[str, ...]) -> list[ModuleDefinition]:
    return [module for module in get_enabled_modules() if user_can_access(module, role_codes)]


def resolve_module_by_path(path: str) -> ModuleDefinition | None:
    normalized = path or "/"
    for module in get_enabled_modules():
        prefixes = module.protected_prefixes or (module.url_prefix,)
        if any(normalized.startswith(prefix) for prefix in prefixes):
            return module
    return None
