"""Selenium UI test. Skipped automatically when selenium/Chrome is unavailable."""
import threading
import unittest
from werkzeug.serving import make_server
from app import create_app

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    HAVE_SELENIUM = True
except ImportError:
    HAVE_SELENIUM = False


@unittest.skipUnless(HAVE_SELENIUM, "selenium not installed")
class UiTest(unittest.TestCase):
    def setUp(self):
        self.server = make_server("127.0.0.1", 5055, create_app())
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        opts = webdriver.ChromeOptions()
        opts.add_argument("--headless=new")
        try:
            self.driver = webdriver.Chrome(options=opts)
        except Exception as exc:
            self.server.shutdown()
            self.skipTest(f"Chrome driver unavailable: {exc}")

    def tearDown(self):
        self.driver.quit()
        self.server.shutdown()

    def test_register_student_shows_in_list(self):
        d = self.driver
        d.get("http://127.0.0.1:5055/")
        d.find_element(By.ID, "name").send_keys("Shanto")
        d.find_element(By.ID, "roll").send_keys("2203086")
        d.find_element(By.ID, "add").click()
        WebDriverWait(d, 5).until(lambda x: "2203086" in x.find_element(By.ID, "list").text)
