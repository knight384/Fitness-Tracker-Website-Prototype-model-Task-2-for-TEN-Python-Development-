from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models import Workout, Exercise

workouts_bp = Blueprint("workouts", __name__)


@workouts_bp.route("/")
@login_required
def index():
    category = request.args.get("category", "")
    query    = current_user.workouts.order_by(Workout.logged_at.desc())

    if category:
        query = query.filter_by(category=category)

    workouts   = query.all()
    categories = [
        "Strength", "Cardio", "HIIT", "Yoga", "CrossFit",
        "Cycling", "Running", "Swimming", "General",
    ]
    return render_template(
        "dashboard/workouts.html",
        workouts=workouts,
        categories=categories,
        selected_category=category,
    )


@workouts_bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    if request.method == "POST":
        title        = request.form.get("title", "").strip()
        category     = request.form.get("category", "General")
        duration_min = int(request.form.get("duration_min", 0) or 0)
        calories     = int(request.form.get("calories", 0) or 0)
        notes        = request.form.get("notes", "").strip()

        if not title:
            flash("Workout title is required.", "danger")
            return redirect(url_for("workouts.new"))

        workout = Workout(
            user_id      = current_user.id,
            title        = title,
            category     = category,
            duration_min = duration_min,
            calories     = calories,
            notes        = notes,
        )
        db.session.add(workout)
        db.session.commit()
        flash(f'Workout "{title}" logged successfully!', "success")
        return redirect(url_for("workouts.index"))

    categories = [
        "Strength", "Cardio", "HIIT", "Yoga", "CrossFit",
        "Cycling", "Running", "Swimming", "General",
    ]
    return render_template("dashboard/workout_form.html", workout=None, categories=categories)


@workouts_bp.route("/<int:workout_id>/edit", methods=["GET", "POST"])
@login_required
def edit(workout_id):
    workout = Workout.query.get_or_404(workout_id)
    if workout.user_id != current_user.id:
        abort(403)

    if request.method == "POST":
        workout.title        = request.form.get("title", "").strip()
        workout.category     = request.form.get("category", "General")
        workout.duration_min = int(request.form.get("duration_min", 0) or 0)
        workout.calories     = int(request.form.get("calories", 0) or 0)
        workout.notes        = request.form.get("notes", "").strip()
        db.session.commit()
        flash("Workout updated.", "success")
        return redirect(url_for("workouts.index"))

    categories = [
        "Strength", "Cardio", "HIIT", "Yoga", "CrossFit",
        "Cycling", "Running", "Swimming", "General",
    ]
    return render_template("dashboard/workout_form.html", workout=workout, categories=categories)


@workouts_bp.route("/<int:workout_id>/delete", methods=["POST"])
@login_required
def delete(workout_id):
    workout = Workout.query.get_or_404(workout_id)
    if workout.user_id != current_user.id:
        abort(403)
    db.session.delete(workout)
    db.session.commit()
    flash("Workout deleted.", "info")
    return redirect(url_for("workouts.index"))
