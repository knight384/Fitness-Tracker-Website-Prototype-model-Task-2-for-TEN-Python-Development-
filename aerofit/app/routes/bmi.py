from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import BMIRecord

bmi_bp = Blueprint("bmi", __name__)


@bmi_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    result = None

    if request.method == "POST":
        try:
            weight_kg = float(request.form.get("weight_kg", 0))
            height_cm = float(request.form.get("height_cm", 0))
        except ValueError:
            flash("Please enter valid numbers.", "danger")
            return redirect(url_for("bmi.index"))

        if weight_kg <= 0 or height_cm <= 0:
            flash("Weight and height must be positive values.", "danger")
            return redirect(url_for("bmi.index"))

        bmi_value, category = BMIRecord.calculate(weight_kg, height_cm)

        # Save to history
        record = BMIRecord(
            user_id   = current_user.id,
            weight_kg = weight_kg,
            height_cm = height_cm,
            bmi       = bmi_value,
            category  = category,
        )
        db.session.add(record)
        db.session.commit()

        result = {
            "bmi"      : bmi_value,
            "category" : category,
            "weight_kg": weight_kg,
            "height_cm": height_cm,
        }

    # Historical records (latest 10)
    history = (
        current_user.bmi_records
        .order_by(BMIRecord.recorded_at.desc())
        .limit(10)
        .all()
    )
    return render_template("dashboard/bmi.html", result=result, history=history)


@bmi_bp.route("/<int:record_id>/delete", methods=["POST"])
@login_required
def delete(record_id):
    record = BMIRecord.query.get_or_404(record_id)
    if record.user_id != current_user.id:
        from flask import abort
        abort(403)
    db.session.delete(record)
    db.session.commit()
    flash("BMI record deleted.", "info")
    return redirect(url_for("bmi.index"))
