from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from database import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(20), unique=True, nullable=False, index=True)
    email = db.Column(db.String(150), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    village = db.Column(db.String(100), nullable=False)
    preferred_language = db.Column(db.String(10), nullable=False, default="en")
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    # Relationships
    farms = db.relationship("FarmDetail", backref="user", lazy=True, cascade="all, delete-orphan")
    recommendations = db.relationship("Recommendation", backref="user", lazy=True, cascade="all, delete-orphan")
    saved_crops = db.relationship("SavedCrop", backref="user", lazy=True, cascade="all, delete-orphan")
    soil_reports = db.relationship("SoilReport", backref="user", lazy=True, cascade="all, delete-orphan")
    crop_health_records = db.relationship("CropHealthRecord", backref="user", lazy=True, cascade="all, delete-orphan")
    expenses = db.relationship("Expense", backref="user", lazy=True, cascade="all, delete-orphan")
    farm_activities = db.relationship("FarmActivity", backref="user", lazy=True, cascade="all, delete-orphan")
    contact_messages = db.relationship("ContactMessage", backref="user", lazy=True, cascade="all, delete-orphan")
    reminders = db.relationship("Reminder", backref="user", lazy=True, cascade="all, delete-orphan")
    activity_logs = db.relationship("ActivityLog", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "mobile": self.mobile,
            "email": self.email,
            "district": self.district,
            "village": self.village,
            "preferred_language": self.preferred_language,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class FarmDetail(db.Model):
    __tablename__ = "farm_details"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    district = db.Column(db.String(100), nullable=True)
    village = db.Column(db.String(100), nullable=True)
    land_area = db.Column(db.Float, nullable=True)
    land_unit = db.Column(db.String(20), nullable=False, default="acres")
    soil_type = db.Column(db.String(60), nullable=True)
    irrigation_type = db.Column(db.String(60), nullable=True)
    water_availability = db.Column(db.String(40), nullable=True)
    soil_ph = db.Column(db.Float, nullable=True)
    nitrogen = db.Column(db.Float, nullable=True)
    phosphorus = db.Column(db.Float, nullable=True)
    potassium = db.Column(db.Float, nullable=True)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    recommendations = db.relationship("Recommendation", backref="farm", lazy=True)


class Recommendation(db.Model):
    __tablename__ = "recommendations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    farm_id = db.Column(db.Integer, db.ForeignKey("farm_details.id"), nullable=True)
    mode = db.Column(db.String(20), nullable=False, default="simple")
    recommended_crops = db.Column(db.JSON, nullable=False)  # List of scored crop dicts
    input_details = db.Column(db.JSON, nullable=False)
    explanation = db.Column(db.JSON, nullable=True)
    is_saved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class SavedCrop(db.Model):
    __tablename__ = "saved_crops"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    crop_id = db.Column(db.String(60), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    saved_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class SoilReport(db.Model):
    __tablename__ = "soil_reports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    file_path = db.Column(db.String(300), nullable=True)
    original_filename = db.Column(db.String(200), nullable=True)
    extracted_values = db.Column(db.JSON, nullable=True)
    confirmed_values = db.Column(db.JSON, nullable=True)
    source_type = db.Column(db.String(30), nullable=False, default="manual")
    uploaded_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class CropHealthRecord(db.Model):
    __tablename__ = "crop_health_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    image_path = db.Column(db.String(300), nullable=False)
    original_filename = db.Column(db.String(200), nullable=True)
    crop_name = db.Column(db.String(80), nullable=True)
    symptoms_notes = db.Column(db.Text, nullable=True)
    analysis_result = db.Column(db.JSON, nullable=False)
    submitted_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    crop = db.Column(db.String(80), nullable=False)
    land_area = db.Column(db.Float, nullable=False)
    land_unit = db.Column(db.String(20), nullable=False, default="acres")
    expense_categories = db.Column(db.JSON, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    expected_price = db.Column(db.Float, nullable=True)
    estimated_yield = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class FarmActivity(db.Model):
    __tablename__ = "farm_activities"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    crop = db.Column(db.String(80), nullable=False)
    activity_type = db.Column(db.String(60), nullable=False)
    activity_date = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class ContactMessage(db.Model):
    __tablename__ = "contact_messages"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    name = db.Column(db.String(120), nullable=False)
    contact = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(40), nullable=False, default="contact")
    submitted_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class Reminder(db.Model):
    __tablename__ = "reminders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    reminder_date = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    activity_type = db.Column(db.String(50), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    details = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
