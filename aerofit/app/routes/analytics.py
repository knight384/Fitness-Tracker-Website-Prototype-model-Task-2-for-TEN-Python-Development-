from datetime import datetime, timedelta
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Workout, WaterLog, BMIRecord

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/")
@login_required
def index():
    # ── 30-day workout frequency ───────────────────────────────────────────────
    labels_30 = []
    data_30   = []
    for i in range(29, -1, -1):
        day       = datetime.utcnow() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = day.replace(hour=23, minute=59, second=59)
        count = current_user.workouts.filter(
            Workout.logged_at >= day_start,
            Workout.logged_at <= day_end,
        ).count()
        labels_30.append(day.strftime("%b %d"))
        data_30.append(count)

    # ── Calorie trend (last 30 days) ───────────────────────────────────────────
    cal_data = []
    for i in range(29, -1, -1):
        day       = datetime.utcnow() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = day.replace(hour=23, minute=59, second=59)
        day_cals  = sum(
            w.calories for w in current_user.workouts.filter(
                Workout.logged_at >= day_start,
                Workout.logged_at <= day_end,
            ).all()
        )
        cal_data.append(day_cals)

    # ── BMI trend ─────────────────────────────────────────────────────────────
    bmi_records = (
        current_user.bmi_records
        .order_by(BMIRecord.recorded_at.asc())
        .limit(20)
        .all()
    )
    bmi_labels = [r.recorded_at.strftime("%b %d") for r in bmi_records]
    bmi_data   = [r.bmi for r in bmi_records]

    # ── Water trend (last 30 days) ────────────────────────────────────────────
    water_data = []
    for i in range(29, -1, -1):
        day       = datetime.utcnow() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = day.replace(hour=23, minute=59, second=59)
        day_total = sum(
            w.amount_ml for w in current_user.water_logs.filter(
                WaterLog.logged_at >= day_start,
                WaterLog.logged_at <= day_end,
            ).all()
        )
        water_data.append(day_total)

    # ── Category breakdown ────────────────────────────────────────────────────
    all_workouts = current_user.workouts.all()
    category_counts: dict[str, int] = {}
    for w in all_workouts:
        category_counts[w.category] = category_counts.get(w.category, 0) + 1
    cat_labels = list(category_counts.keys())
    cat_data   = list(category_counts.values())

    # ── Summary stats ─────────────────────────────────────────────────────────
    total_workouts     = len(all_workouts)
    total_minutes      = sum(w.duration_min for w in all_workouts)
    total_calories_all = sum(w.calories for w in all_workouts)

    context = {
        "labels_30"        : labels_30,
        "data_30"          : data_30,
        "cal_data"         : cal_data,
        "bmi_labels"       : bmi_labels,
        "bmi_data"         : bmi_data,
        "water_data"       : water_data,
        "cat_labels"       : cat_labels,
        "cat_data"         : cat_data,
        "total_workouts"   : total_workouts,
        "total_minutes"    : total_minutes,
        "total_calories_all": total_calories_all,
    }
    return render_template("dashboard/analytics.html", **context)
