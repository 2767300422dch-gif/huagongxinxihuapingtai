from flask import Blueprint, render_template


contract_review_bp = Blueprint("contract_review", __name__, template_folder="templates")


@contract_review_bp.route("/")
def index():
    return render_template(
        "contract_review/index.html",
        module_title="合同审核评估系统",
        module_code="CONTRACT REVIEW",
        return_path="/dashboard",
        summary_text="当前保留独立模块入口，后续可以继续接入合同台账、智能审查、风险提示与续签跟踪能力。",
        points=[
            "独立前缀已保留：/contract-review/",
            "后续可以接入合同列表、合同详情、AI 梳理、到期提醒等模块页面。",
            "当前页面为模块并入占位页，避免后续合并项目时与主站模板冲突。",
        ],
    )
