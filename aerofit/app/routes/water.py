from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import WaterLog

water_bp = Blueprint("water", __name__)


@water_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        try:
            amount_ml = int(request.form.get("amount_ml", 0))
        except ValueError:
            flash("Please enter a valid amount.", "danger")
            return redirect(url_for("water.index"))

        if amount_ml <= 0:
            flash("Amount must be greater than 0.", "danger")
            return redirect(url_for("water.index"))

        note = request.form.get("note", "").strip()
        log  = WaterLog(user_id=current_user.id, amount_ml=amount_ml, note=note)
        db.session.add(log)
        db.session.commit()
        flash(f"Logged {amount_ml} ml of water!", "success")
        return redirect(url_for("water.index"))

    # Today's logs
    today       = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_logs  = (
        current_user.water_logs
        .filter(WaterLog.logged_at >= today_start)
        .order_by(WaterLog.logged_at.desc())
        .all()
    )
    today_total_ml = sum(w.amount_ml for w in today_logs)

    goal_ml  = current_user.profile.daily_water_goal_ml if current_user.profile else 2500
    water_pct = min(round((today_total_ml / goal_ml) * 100), 100) if goal_ml else 0

    # Last 7 days chart data
    chart_labels = []
    chart_data   = []
    for i in range(6, -1, -1):
        day       = datetime.utcnow() - timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end   = day.replace(hour=23, minute=59, second=59)
        day_total = sum(
            w.amount_ml for w in current_user.water_logs.filter(
                WaterLog.logged_at >= day_start,
                WaterLog.logged_at <= day_end,
            ).all()
        )
        chart_labels.append(day.strftime("%a"))
        chart_data.append(day_total)

    context = {
        "today_logs"    : today_logs,
        "today_total_ml": today_total_ml,
        "goal_ml"       : goal_ml,
        "water_pct"     : water_pct,
        "chart_labels"  : chart_labels,
        "chart_data"    : chart_data,
        "quick_amounts" : [150, 200, 250, 300, 350, 500],
    }
    return render_template("dashboard/water.html", **context)


@water_bp.route("/<int:log_id>/delete", methods=["POST"])
@login_required
def delete(log_id):
    log = WaterLog.query.get_or_404(log_id)
    if log.user_id != current_user.id:
        from flask import abort
        abort(403)
    db.session.delete(log)
    db.session.commit()
    flash("Water log deleted.", "info")
    return redirect(url_for("water.index"))
