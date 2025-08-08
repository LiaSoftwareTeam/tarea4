from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import random
import string

def wait_for_element(driver, by, value, timeout=10):
    """Espera a que un elemento esté presente en el DOM y sea visible."""
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located((by, value))
        )
        return element
    except TimeoutException:
        return None

def wait_for_elements(driver, by, value, timeout=10):
    """Espera a que los elementos estén presentes en el DOM y sean visibles."""
    try:
        elements = WebDriverWait(driver, timeout).until(
            EC.visibility_of_all_elements_located((by, value))
        )
        return elements
    except TimeoutException:
        return []

def element_exists(driver, by, value):
    """Verifica si un elemento existe en la página."""
    try:
        driver.find_element(by, value)
        return True
    except NoSuchElementException:
        return False

def check_element_exists(driver, by, value):
    """Verifica si un elemento existe en la página (alias de element_exists)."""
    return element_exists(driver, by, value)

def generate_random_string(length=10):
    """Genera una cadena aleatoria de caracteres."""
    letters = string.ascii_letters
    return ''.join(random.choice(letters) for i in range(length))

def generate_random_email():
    """Genera un correo electrónico aleatorio."""
    username = generate_random_string(8)
    domain = generate_random_string(5).lower()
    return f"{username}@{domain}.com"

def generate_random_phone():
    """Genera un número de teléfono aleatorio."""
    return ''.join(random.choice(string.digits) for i in range(10))

def fill_form_field(driver, field_id, value):
    """Rellena un campo de formulario con un valor."""
    field = driver.find_element("id", field_id)
    field.clear()
    field.send_keys(value)
    return field

def get_alert_text(driver, timeout=5):
    """Obtiene el texto de una alerta si está presente."""
    try:
        alert = WebDriverWait(driver, timeout).until(EC.alert_is_present())
        text = alert.text
        alert.accept()
        return text
    except TimeoutException:
        return None

def scroll_to_element(driver, element):
    """Desplaza la página hasta un elemento."""
    driver.execute_script("arguments[0].scrollIntoView(true);", element)
    # Pequeña pausa para asegurar que el elemento es visible
    driver.execute_script("window.scrollBy(0, -100);")

def click_element(driver, by, value):
    """Hace clic en un elemento después de esperar a que esté disponible."""
    element = wait_for_element(driver, by, value)
    if element:
        scroll_to_element(driver, element)
        element.click()
        return True
    return False

def get_text_from_element(driver, by, value):
    """Obtiene el texto de un elemento."""
    element = wait_for_element(driver, by, value)
    if element:
        return element.text
    return None