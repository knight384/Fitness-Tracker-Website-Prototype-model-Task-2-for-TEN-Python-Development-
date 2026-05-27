from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import UserProfile

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    profile = current_user.profile

    # Auto-create profile row if missing
    if profile is None:
        profile = UserProfile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()

    if request.method == "POST":
        section = request.form.get("section", "account")

        if section == "account":
            current_user.full_name     = request.form.get("full_name", "").strip()
            current_user.fitness_level = request.form.get("fitness_level", "Beginner")
            db.session.commit()
            flash("Account info updated.", "success")

        elif section == "body":
            try:
                profile.age       = int(request.form.get("age", 0) or 0)
                profile.height_cm = float(request.form.get("height_cm", 0) or 0)
                profile.weight_kg = float(request.form.get("weight_kg", 0) or 0)
            except ValueError:
                flash("Please enter valid numbers.", "danger")
                return redirect(url_for("profile.index"))
            profile.goal = request.form.get("goal", "").strip()
            db.session.commit()
            flash("Body metrics updated.", "success")

        elif section == "water":
            try:
                profile.daily_water_goal_ml = int(request.form.get("daily_water_goal_ml", 2500) or 2500)
            except ValueError:
                flash("Please enter a valid water goal.", "danger")
                return redirect(url_for("profile.index"))
            db.session.commit()
            flash("Water goal updated.", "success")

        elif section == "password":
            current_pw  = request.form.get("current_password", "")
            new_pw      = request.form.get("new_password", "")
            confirm_pw  = request.form.get("confirm_password", "")

            if not current_user.check_password(current_pw):
                flash("Current password is incorrect.", "danger")
                return redirect(url_for("profile.index"))

            if new_pw != confirm_pw:
                flash("New passwords do not match.", "danger")
                return redirect(url_for("profile.index"))

            if len(new_pw) < 8:
                flash("Password must be at least 8 characters.", "danger")
                return redirect(url_for("profile.index"))

            current_user.set_password(new_pw)
            db.session.commit()
            flash("Password changed successfully.", "success")

        return redirect(url_for("profile.index"))

    fitness_levels = ["Beginner", "Intermediate", "Advanced", "Elite"]
    goals = [
        "Lose Weight", "Build Muscle", "Improve Endurance",
        "Increase Flexibility", "General Fitness", "Sports Performance",
    ]
    return render_template(
        "dashboard/profile.html",
        profile=profile,
        fitness_levels=fitness_levels,
        goals=goals,
    )
