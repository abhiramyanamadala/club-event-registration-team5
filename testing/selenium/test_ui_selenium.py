"""Selenium WebDriver UI tests (week8-baseline).

Run against a freshly seeded local server:
    flask --app clubevents seed --load-students 200
    flask --app clubevents run
    pytest -m selenium testing/selenium
Set BASE_URL to test another address. Chrome must be installed; Selenium Manager
downloads the matching driver automatically. Set HEADLESS=0 to watch the browser.
"""
import os
import time
from datetime import datetime, timedelta

import pytest

webdriver = pytest.importorskip("selenium.webdriver")
from selenium.webdriver.common.by import By  # noqa: E402

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:5000")
PW = "demo1234"
pytestmark = pytest.mark.selenium


@pytest.fixture(scope="module")
def driver():
    opts = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS", "1") != "0":
        opts.add_argument("--headless=new")
    d = webdriver.Chrome(options=opts)
    d.implicitly_wait(3)
    yield d
    d.quit()


def login(d, reg_no):
    d.get(BASE + "/login")
    if d.find_elements(By.ID, "logout"):
        d.find_element(By.ID, "logout").click()
        d.get(BASE + "/login")
    d.find_element(By.ID, "register_no").send_keys(reg_no)
    d.find_element(By.ID, "password").send_keys(PW)
    d.find_element(By.ID, "login").click()


def flash_text(d):
    return " ".join(e.text for e in d.find_elements(By.CSS_SELECTOR, ".flash"))


def test_tc01_create_event(driver):                     # S1, FR1
    login(driver, "COORD001")
    driver.get(BASE + "/coordinator/events/new")
    day = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d")
    driver.find_element(By.ID, "title").send_keys("Selenium Demo Talk")
    driver.execute_script("document.getElementById('event_date').value = arguments[0];", day)
    driver.execute_script("document.getElementById('start_time').value = '15:00';")
    driver.execute_script("document.getElementById('end_time').value = '16:00';")
    driver.find_element(By.ID, "venue").send_keys("Seminar Room 1")
    driver.find_element(By.ID, "description").send_keys("Talk created by the UI test.")
    driver.find_element(By.ID, "save-event").click()
    assert "Event created" in flash_text(driver)
    driver.get(BASE + "/")
    assert "Selenium Demo Talk" in driver.find_element(By.ID, "event-list").text


def open_event(driver, title):
    driver.get(BASE + "/")
    driver.find_element(By.LINK_TEXT, title).click()


def test_tc02_register(driver):                         # S2, FR2, NFR1
    login(driver, "STU005")
    started = time.perf_counter()
    open_event(driver, "Intro to Git Workshop")
    driver.find_element(By.ID, "register").click()
    elapsed = time.perf_counter() - started
    assert "You are registered" in flash_text(driver)
    assert elapsed < 30, f"registration took {elapsed:.1f} s (NFR1 limit 30 s)"


def test_tc03_register_twice_refused(driver):           # S3, NFR2
    open_event(driver, "Intro to Git Workshop")
    driver.find_element(By.ID, "register").click()
    assert "already registered" in flash_text(driver)


def test_tc04_cancel(driver):                           # S4, FR3
    open_event(driver, "Intro to Git Workshop")
    driver.find_element(By.ID, "cancel").click()
    assert "has been cancelled" in flash_text(driver)


def test_tc06_register_past_event_refused(driver):      # S6, FR2
    driver.get(BASE + "/events/4")                       # seeded event that has ended
    driver.find_element(By.ID, "register").click()
    assert "has already ended" in flash_text(driver)


def test_tc07_reminder_shown(driver):                   # S7, FR6
    login(driver, "STU001")                              # seeded: registered for event starting within a day
    driver.get(BASE + "/my-registrations")
    assert driver.find_elements(By.CSS_SELECTOR, ".flash.reminder")


def test_tc08_mark_attendance(driver):                  # S8, FR5 (event 2 must have started; see demo script)
    login(driver, "COORD001")
    driver.get(BASE + "/coordinator/events/2")
    buttons = driver.find_elements(By.ID, "attend-STU001")
    if not buttons:
        pytest.skip("Attendance button appears once event 2 is in progress or STU001 is still registered.")
    buttons[0].click()
    assert "Marked as attended" in flash_text(driver)


def test_tc09_download_and_access_control(driver):      # S9, FR4, NFR4
    login(driver, "COORD001")
    driver.get(BASE + "/coordinator/events/1")
    assert driver.find_element(By.ID, "download").get_attribute("href").endswith("participants.csv")
    login(driver, "COORD002")
    driver.get(BASE + "/coordinator/events/1")
    assert "Access denied" in driver.find_element(By.TAG_NAME, "h1").text


def test_tc10_event_report(driver):                     # S10, FR7
    login(driver, "COORD002")
    driver.get(BASE + "/coordinator/events/4/report")
    assert driver.find_element(By.ID, "count-attended").text == "2"
    assert driver.find_element(By.ID, "count-no_show").text == "1"


# ----------------------------------------------------------------- CR1 (post-week8-waitlist)

def test_tc14_full_event_joins_waiting_list(driver):     # CR1
    login(driver, "STU007")
    driver.get(BASE + "/events/3")                      # seeded: 2 seats, both taken
    driver.find_element(By.ID, "register").click()
    assert "on the waiting list" in flash_text(driver)


def test_tc15_cancel_fills_seat_from_waiting_list(driver):  # CR1, S4
    login(driver, "STU001")                              # holds a seat on event 3
    driver.get(BASE + "/events/3")
    driver.find_element(By.ID, "cancel").click()
    assert "has been cancelled" in flash_text(driver)
    login(driver, "STU003")                              # first on the seeded waiting list
    driver.get(BASE + "/my-registrations")
    assert driver.find_elements(By.ID, "promoted-3")
