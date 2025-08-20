# assess.py
from flask import Blueprint, render_template
from questions import questions  # import from separate file

assessment_bp = Blueprint("assessment", __name__)

@assessment_bp.route("/assessment")
def assessment():
    return render_template("assessment.html", questions=questions)
