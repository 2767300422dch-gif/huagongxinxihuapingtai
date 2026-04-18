from flask import Blueprint, render_template


training_agent_matrix_bp = Blueprint("training_agent_matrix", __name__, template_folder="templates")


@training_agent_matrix_bp.route("/")
def index():
    return render_template("training_agent_matrix/index.html")
