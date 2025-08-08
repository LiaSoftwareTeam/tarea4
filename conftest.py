import os
import pytest
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "http://localhost/app/api"

os.makedirs(os.path.join(os.path.dirname(__file__), "screenshots"), exist_ok=True)
os.makedirs(os.path.join(os.path.dirname(__file__), "reports"), exist_ok=True)

@pytest.fixture(scope="function")
def driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(10)
    
    yield driver
    
    driver.quit()

@pytest.fixture(scope="function")
def take_screenshot(driver):
    def _take_screenshot(name):
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        screenshot_name = f"{name}_{timestamp}.png"
        screenshot_path = os.path.join(os.path.dirname(__file__), "screenshots", screenshot_name)
        driver.save_screenshot(screenshot_path)
        return screenshot_path
    return _take_screenshot

@pytest.fixture(scope="function")
def wait_for_page_load(driver):
    def _wait_for_page_load(timeout=10):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if driver.execute_script("return document.readyState") == "complete":
                return True
            time.sleep(0.1)
        return False
    return _wait_for_page_load

@pytest.fixture(scope="function")
def login_page(driver):
    driver.get(f"{BASE_URL}/login.html")
    return driver

@pytest.fixture(scope="function")
def home_page(driver):
    driver.get(f"{BASE_URL}/index.php")
    return driver

@pytest.fixture(scope="function")
def libros_page(driver):
    driver.get(f"{BASE_URL}/libros.php")
    return driver

@pytest.fixture(scope="function")
def autores_page(driver):
    driver.get(f"{BASE_URL}/autores.php")
    return driver

@pytest.fixture(scope="function")
def contacto_page(driver):
    driver.get(f"{BASE_URL}/contacto.php")
    return driver
