from datetime import datetime, timedelta
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Workout, WaterLog, BMIRecord

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    today  = datetime.utcnow().date()
    week_ago = datetime.utcnow() - timedelta(days=7)

    # ── Stats cards ────────────────────────────────────────────────────────────
    total_workouts  = current_user.workouts.count()
    weekly_workouts = current_user.workouts.filter(Workout.logged_at >= week_ago).count()

    total_calories = (
        current_user.workouts
        .with_entities(Workout.calories)
        .filter(Workout.logged_at >= week_ago)
        .all()
    )
    weekly_calories = sum(c[0] for c in total_calories)

    # Water today
    today_start = datetime.combine(today, datetime.min.time())
    water_today_ml = sum(
        w.amount_ml
        for w in current_user.water_logs.filter(WaterLog.logged_at >= today_start).all()
    )
    water_goal_ml = current_user.profile.daily_water_goal_ml if current_user.profile else 2500
    water_pct     = min(round((water_today_ml / water_goal_ml) * 100), 100) if water_goal_ml else 0

    # Latest BMI
    latest_bmi = (
        current_user.bmi_records
        .order_by(BMIRecord.recorded_at.desc())
        .first()
    )

    # Recent workouts (last 5)
    recent_workouts = (
        current_user.workouts
        .order_by(Workout.logged_at.desc())
        .limit(5)
        .all()
    )

    # Weekly workout chart data (workouts per day last 7 days)
    chart_labels = []
    chart_data   = []
    for i in range(6, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = day.replace(hour=23, minute=59, second=59)
        count = current_user.workouts.filter(
            Workout.logged_at >= day_start,
            Workout.logged_at <= day_end,
        ).count()
        chart_labels.append(day.strftime("%a"))
        chart_data.append(count)

    context = {
        "total_workouts" : total_workouts,
        "weekly_workouts": weekly_workouts,
        "weekly_calories": weekly_calories,
        "water_today_ml" : water_today_ml,
        "water_goal_ml"  : water_goal_ml,
        "water_pct"      : water_pct,
        "latest_bmi"     : latest_bmi,
        "recent_workouts": recent_workouts,
        "chart_labels"   : chart_labels,
        "chart_data"     : chart_data,
    }
    return render_template("dashboard/index.html", **context)
