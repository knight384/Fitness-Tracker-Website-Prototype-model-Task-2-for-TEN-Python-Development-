from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


# ── User Loader ───────────────────────────────────────────────────────────────
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ── Models ────────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    """Core user account."""
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(64), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name     = db.Column(db.String(128), default="")
    avatar_url    = db.Column(db.String(256), default="")
    fitness_level = db.Column(db.String(32), default="Beginner")   # Beginner / Intermediate / Elite
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    workouts     = db.relationship("Workout",     backref="user", lazy="dynamic", cascade="all, delete-orphan")
    bmi_records  = db.relationship("BMIRecord",   backref="user", lazy="dynamic", cascade="all, delete-orphan")
    water_logs   = db.relationship("WaterLog",    backref="user", lazy="dynamic", cascade="all, delete-orphan")
    profile      = db.relationship("UserProfile", backref="user", uselist=False,  cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class UserProfile(db.Model):
    """Extended profile / fitness metrics."""
    __tablename__ = "user_profiles"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    age          = db.Column(db.Integer, default=0)
    height_cm    = db.Column(db.Float, default=0.0)
    weight_kg    = db.Column(db.Float, default=0.0)
    goal         = db.Column(db.String(128), default="")           # e.g. "Lose Weight"
    daily_water_goal_ml = db.Column(db.Integer, default=2500)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Workout(db.Model):
    """Single workout session."""
    __tablename__ = "workouts"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title        = db.Column(db.String(128), nullable=False)
    category     = db.Column(db.String(64), default="General")    # Strength / Cardio / HIIT / Yoga …
    duration_min = db.Column(db.Integer, default=0)
    calories     = db.Column(db.Integer, default=0)
    notes        = db.Column(db.Text, default="")
    logged_at    = db.Column(db.DateTime, default=datetime.utcnow)

    exercises = db.relationship("Exercise", backref="workout", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Workout {self.title}>"


class Exercise(db.Model):
    """Individual exercise within a workout."""
    __tablename__ = "exercises"

    id         = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    name       = db.Column(db.String(128), nullable=False)
    sets       = db.Column(db.Integer, default=0)
    reps       = db.Column(db.Integer, default=0)
    weight_kg  = db.Column(db.Float, default=0.0)

    def __repr__(self):
        return f"<Exercise {self.name}>"


class BMIRecord(db.Model):
    """Historical BMI / body-composition snapshot."""
    __tablename__ = "bmi_records"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    weight_kg  = db.Column(db.Float, nullable=False)
    height_cm  = db.Column(db.Float, nullable=False)
    bmi        = db.Column(db.Float, nullable=False)
    category   = db.Column(db.String(32), default="")    # Underweight / Normal / Overweight / Obese
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def calculate(weight_kg: float, height_cm: float) -> tuple[float, str]:
        if height_cm <= 0 or weight_kg <= 0:
            return 0.0, "N/A"
        bmi = weight_kg / ((height_cm / 100) ** 2)
        bmi = round(bmi, 1)
        if bmi < 18.5:
            category = "Underweight"
        elif bmi < 25:
            category = "Normal Weight"
        elif bmi < 30:
            category = "Overweight"
        else:
            category = "Obese"
        return bmi, category

    def __repr__(self):
        return f"<BMIRecord {self.bmi}>"


class WaterLog(db.Model):
    """Daily water-intake log entry."""
    __tablename__ = "water_logs"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount_ml  = db.Column(db.Integer, nullable=False)
    logged_at  = db.Column(db.DateTime, default=datetime.utcnow)
    note       = db.Column(db.String(128), default="")

    def __repr__(self):
        return f"<WaterLog {self.amount_ml}ml>"
