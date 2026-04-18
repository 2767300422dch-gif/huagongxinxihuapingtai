from flask import Blueprint, render_template


micro_classroom_bp = Blueprint("micro_classroom", __name__, template_folder="templates")


@micro_classroom_bp.route("/")
def index():
    return render_template(
        "micro_classroom/index.html",
        module_title="华工微课堂",
        module_code="MICRO CLASSROOM",
        return_path="/dashboard",
        summary_text="当前保留独立模块入口，后续可以继续接入课程资源、分类展示、外链收纳和访问统计页面。",
        points=[
            "独立前缀已保留：/micro-classroom/",
            "后续可以接入课程列表、课程详情、外部资源入口和统计面板等页面。",
            "当前页面为模块并入占位页，方便后续继续合并知识培训项目。",
        ],
    )
