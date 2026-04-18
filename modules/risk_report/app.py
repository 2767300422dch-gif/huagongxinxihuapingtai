from flask import Flask, render_template


app = Flask(__name__, template_folder="templates")


@app.route("/")
def index():
    return render_template(
        "index.html",
        module_title="AI智能化园区风险管控报告编制系统",
        module_code="RISK REPORT",
        return_path="/dashboard",
        summary_text="已预留独立子系统挂载入口，后续可直接并入真实报告编制项目代码与模板。",
        points=[
            "独立前缀已预留：/risk-report/",
            "后续可接入模板选择、参数录入、AI生成、人工修订、导出归档等流程",
            "当前页面为模块并入占位页，用于保证主站结构先稳定"
        ],
    )
