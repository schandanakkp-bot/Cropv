import os
from datetime import datetime, timedelta, timezone
from database import db
from database.models import (
    User,
    FarmDetail,
    Recommendation,
    SavedCrop,
    Expense,
    FarmActivity,
    Reminder,
    ActivityLog,
)


def init_db(app):
    """Initialize SQLite tables, upload folders, and demo seed data."""
    os.makedirs(app.config.get("INSTANCE_DIR", os.path.join(app.root_path, "instance")), exist_ok=True)
    os.makedirs(app.config["HEALTH_UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["SOIL_UPLOAD_FOLDER"], exist_ok=True)

    with app.app_context():
        db.create_all()
        seed_demo_data()


def seed_demo_data():
    """Seed one realistic demo farmer account if database is empty."""
    if User.query.first() is not None:
        return

    demo_user = User(
        full_name="Ramesh Gowda",
        mobile="9876543210",
        email="ramesh@cropvision.demo",
        district="Mandya",
        village="Maddur",
        preferred_language="en",
    )
    demo_user.set_password("farmer123")
    db.session.add(demo_user)
    db.session.flush()

    farm = FarmDetail(
        user_id=demo_user.id,
        district="Mandya",
        village="Maddur",
        land_area=3.5,
        land_unit="acres",
        soil_type="Red Loam",
        irrigation_type="Canal",
        water_availability="Medium",
        soil_ph=6.6,
        nitrogen=82.0,
        phosphorus=44.0,
        potassium=48.0,
    )
    db.session.add(farm)
    db.session.flush()

    rec = Recommendation(
        user_id=demo_user.id,
        farm_id=farm.id,
        mode="simple",
        input_details={
            "district": "Mandya",
            "village": "Maddur",
            "land_area": 3.5,
            "land_unit": "acres",
            "season": "Kharif",
            "soil_type": "Red Loam",
            "irrigation_type": "Canal",
            "water_availability": "Medium",
            "budget": 45000,
            "previous_crop": "Groundnut",
        },
        recommended_crops=[
            {"crop_id": "ragi", "score": 92, "category": "Highly Suitable"},
            {"crop_id": "maize", "score": 87, "category": "Highly Suitable"},
            {"crop_id": "rice", "score": 78, "category": "Suitable"},
        ],
        explanation={
            "summary": "Matched Kharif season, Red Loam soil, medium canal irrigation, and rotation after Groundnut."
        },
        is_saved=True,
    )
    db.session.add(rec)

    saved = SavedCrop(
        user_id=demo_user.id,
        crop_id="ragi",
        notes="Good fit for Red Loam Kharif plot after groundnut rotation.",
    )
    db.session.add(saved)

    expense = Expense(
        user_id=demo_user.id,
        crop="Ragi (Finger Millet)",
        land_area=2.0,
        land_unit="acres",
        expense_categories={
            "seed": 1800,
            "fertiliser": 4500,
            "labour": 9500,
            "irrigation": 2000,
            "equipment": 3500,
            "transport": 1500,
            "other": 1200,
        },
        total_cost=24000,
        expected_price=3850,
        estimated_yield=18,
    )
    db.session.add(expense)

    today = datetime.now(timezone.utc).date()
    activity = FarmActivity(
        user_id=demo_user.id,
        crop="Ragi (Finger Millet)",
        activity_type="Land Preparation",
        activity_date=(today - timedelta(days=5)).isoformat(),
        notes="Ploughed 2-acre plot and applied compost before monsoon onset.",
    )
    db.session.add(activity)

    reminder1 = Reminder(
        user_id=demo_user.id,
        title="Check soil moisture & drainage channels",
        description="Inspect field bunds before Kharif sowing.",
        reminder_date=(today + timedelta(days=2)).isoformat(),
        status="pending",
    )
    reminder2 = Reminder(
        user_id=demo_user.id,
        title="Procure certified Ragi GPU-28 seeds",
        description="Verify germination rate at local Raitha Samparka Kendra.",
        reminder_date=(today + timedelta(days=5)).isoformat(),
        status="pending",
    )
    db.session.add_all([reminder1, reminder2])

    log1 = ActivityLog(
        user_id=demo_user.id,
        activity_type="recommendation",
        title="Generated Kharif Crop Recommendation",
        details={"mode": "simple", "top_crop": "ragi", "score": 92},
    )
    log2 = ActivityLog(
        user_id=demo_user.id,
        activity_type="expense",
        title="Saved Expense Plan for Ragi (2.0 acres)",
        details={"total_cost": 24000},
    )
    db.session.add_all([log1, log2])
    db.session.commit()
