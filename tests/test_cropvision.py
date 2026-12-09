import io
import os
import sys
import tempfile
import unittest
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from database import db
from database.models import User


class CropVisionTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test.db")
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": f"sqlite:///{self.db_path}",
                "HEALTH_UPLOAD_FOLDER": os.path.join(self.tmp_dir.name, "health"),
                "SOIL_UPLOAD_FOLDER": os.path.join(self.tmp_dir.name, "soil"),
                "WEATHER_CACHE_FILE": os.path.join(self.tmp_dir.name, "weather_cache.json"),
                "INSTANCE_DIR": self.tmp_dir.name,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()
        self.tmp_dir.cleanup()

    def _login_demo(self):
        return self.client.post(
            "/login",
            data={"identifier": "9876543210", "password": "farmer123", "selected_lang": "en", "lang_explicit": "0"},
            follow_redirects=True,
        )

    def test_demo_login_and_dashboard(self):
        resp = self._login_demo()
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Ramesh Gowda", resp.data)

        dash = self.client.get("/dashboard")
        self.assertEqual(dash.status_code, 200)
        self.assertIn(b"Mandya", dash.data)
        # Ensure no language switcher exists on dashboard
        self.assertNotIn(b"Select Language", dash.data)

    def test_registration_and_kannada_persistence(self):
        resp = self.client.post(
            "/register",
            data={
                "full_name": "Suresh Patil",
                "mobile": "9123456789",
                "email": "suresh@example.com",
                "password": "password123",
                "confirm_password": "password123",
                "district": "Dharwad",
                "village": "Kalghatgi",
                "preferred_language": "kn",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        # Kannada home heading should render
        self.assertIn("ಉತ್ತಮ ಕೃಷಿಗಾಗಿ".encode("utf-8"), resp.data)

        # Logout and login again without selecting language -> should retain Kannada
        self.client.get("/logout")
        resp2 = self.client.post(
            "/login",
            data={"identifier": "9123456789", "password": "password123", "selected_lang": "en", "lang_explicit": "0"},
            follow_redirects=True,
        )
        self.assertIn("ಉತ್ತಮ ಕೃಷಿಗಾಗಿ".encode("utf-8"), resp2.data)

    def test_simple_and_advanced_recommendations_and_privacy(self):
        self._login_demo()

        # Simple mode recommendation
        res = self.client.post(
            "/recommend",
            data={
                "mode": "simple",
                "district": "Mandya",
                "village": "Maddur",
                "land_area": "2.5",
                "land_unit": "acres",
                "season": "Kharif",
                "soil_type": "Red Loam",
                "irrigation_type": "Rain-fed",
                "water_availability": "Low",
                "budget": "25000",
                "previous_crop": "Groundnut",
            },
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Ragi", res.data)

        # Advanced mode recommendation
        res_adv = self.client.post(
            "/recommend",
            data={
                "mode": "advanced",
                "soil_ph": "6.5",
                "nitrogen": "90",
                "phosphorus": "50",
                "potassium": "50",
                "temperature": "20",
                "humidity": "60",
                "rainfall": "450",
                "soil_type": "Alluvial",
                "irrigation_type": "Canal",
            },
            follow_redirects=True,
        )
        self.assertEqual(res_adv.status_code, 200)
        self.assertIn(b"Suitability Score", res_adv.data)

        # Register second user and verify user 2 cannot view user 1's recommendation #1
        self.client.get("/logout")
        self.client.post(
            "/register",
            data={
                "full_name": "Other Farmer",
                "mobile": "9998887776",
                "password": "password123",
                "confirm_password": "password123",
                "district": "Hassan",
                "village": "Belur",
                "preferred_language": "en",
            },
            follow_redirects=True,
        )
        forbidden = self.client.get("/recommend/results/1")
        self.assertEqual(forbidden.status_code, 404)

    def test_crop_health_soil_expense_market_diary_history(self):
        self._login_demo()

        # Crop health image upload
        img_bytes = io.BytesIO()
        Image.new("RGB", (64, 64), color=(50, 160, 50)).save(img_bytes, format="PNG")
        img_bytes.seek(0)
        ch = self.client.post(
            "/crop-health",
            data={"leaf_image": (img_bytes, "leaf.png"), "crop_name": "Ragi", "symptoms_notes": "Healthy test"},
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertEqual(ch.status_code, 200)
        self.assertIn(b"Visual Demo Check", ch.data)

        # Soil report text extraction
        soil_txt = io.BytesIO(b"Soil pH: 6.4\nNitrogen: 88\nPhosphorus: 42\nPotassium: 51\n")
        sr = self.client.post(
            "/soil-report",
            data={"action": "upload", "soil_file": (soil_txt, "soil_card.txt")},
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertEqual(sr.status_code, 200)
        self.assertIn(b"6.4", sr.data)

        # Expense calculation & save
        exp = self.client.post(
            "/expenses",
            data={
                "action": "save",
                "crop": "Maize",
                "land_area": "2",
                "land_unit": "acres",
                "seed_cost": "2000",
                "fertiliser_cost": "4000",
                "labour_cost": "6000",
                "irrigation_cost": "1000",
                "equipment_cost": "2000",
                "transport_cost": "1000",
                "other_cost": "500",
                "estimated_yield": "30",
                "expected_price": "2200",
            },
            follow_redirects=True,
        )
        self.assertEqual(exp.status_code, 200)
        self.assertIn(b"Maize", exp.data)

        # Market, Knowledge, Diary, History, About, Contact, Beginner Guide
        for path in ["/market?crop=ragi", "/knowledge", "/diary", "/history", "/about", "/contact", "/crops/ragi", "/beginner-guide"]:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, f"Failed on {path}")

        # Verify contact page has clickable team contacts and login has single language select
        contact_res = self.client.get("/contact")
        self.assertIn(b"tel:+919380112346", contact_res.data)
        self.assertIn(b"tel:+916364404875", contact_res.data)
        self.assertIn(b"mailto:schandanakkp@gmail.com", contact_res.data)

        # Verify beginner guide milestone save works
        bg_res = self.client.post(
            "/beginner-guide",
            data={
                "action": "add_milestones",
                "land_area": "3",
                "land_unit": "acres",
                "soil_type": "Red Loam",
                "water_availability": "Medium",
                "budget": "45000",
                "goal_style": "high_profit",
                "market_access": "near_town",
            },
            follow_redirects=True,
        )
        self.assertEqual(bg_res.status_code, 200)
        self.assertIn(b"Stage 1:", bg_res.data)


if __name__ == "__main__":
    unittest.main()
