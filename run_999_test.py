import re
import sys
import time
import argparse
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://999.md"
SEARCH_TERM = "computer"

def make_driver():
    opts = Options()
    opts.set_capability("pageLoadStrategy", "none")
    driver = webdriver.Firefox(service=Service(), options=opts)
    driver.maximize_window()
    driver.set_page_load_timeout(20)
    driver.set_script_timeout(15)
    driver.implicitly_wait(0)
    return driver

def assert_true(cond, msg):
    if not cond:
        print(f"[FAIL] {msg}")
        sys.exit(1)

def find_search_input(driver, timeout=5.0):
    selectors = [
        '[data-testid="search-input"]',
        'input[placeholder="Căutare în anunțuri"]',
        'input[placeholder*="Căutare" i]',
    ]
    start = time.time()
    poll = 0.05
    end_time = start + timeout
    while time.time() < end_time:
        try:
            el = driver.execute_script(
                """
                const sels = arguments[0];
                for (const s of sels) {
                    const cand = document.querySelector(s);
                    if (!cand) continue;
                    const st = window.getComputedStyle(cand);
                    const visible = cand.offsetParent !== null && st.visibility !== 'hidden' && st.display !== 'none';
                    const enabled = !cand.disabled && !cand.readOnly;
                    if (visible && enabled) return cand;
                }
                return null;
                """,
                selectors,
            )
            if el:
                driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].focus();", el)
                return el
        except Exception:
            pass
        time.sleep(poll)
    return None

def slow_type(element, text, delay):
    element.click()
    try:
        element.clear()
    except Exception:
        pass
    for ch in text:
        element.send_keys(ch)
        time.sleep(delay)

def main(speed):
    driver = make_driver()
    try:
        driver.get(BASE_URL)
        WebDriverWait(driver, 10, poll_frequency=0.05).until(
            EC.presence_of_element_located((By.TAG_NAME, "header"))
        )
        search_box = find_search_input(driver)
        assert_true(search_box is not None, "Search input not found.")
        slow_type(search_box, SEARCH_TERM, speed)
        search_box.send_keys(Keys.ENTER)
        WebDriverWait(driver, 15, poll_frequency=0.05).until(
            EC.any_of(
                EC.title_contains(SEARCH_TERM),
                EC.presence_of_element_located(
                    (By.XPATH, "//*[contains(translate(.,'COMPUTER','computer'),'computer')]")
                ),
            )
        )
        print("[SUCCESS] Search results displayed.")
        time.sleep(5)
        sys.exit(0)
    except Exception as e:
        print(f"[FAIL] {e}")
        sys.exit(1)
    finally:
        driver.quit()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--speed", type=float, default=0.05)
    args = parser.parse_args()
    main(speed=args.speed)
