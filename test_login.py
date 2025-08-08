import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from utils.helpers import wait_for_element, check_element_exists, get_alert_text


class TestLogin:

    def test_login_successful(self, login_page, screenshot_on_failure):
        driver = login_page
        driver.save_screenshot('screenshots/login_initial.png')
        email_input = wait_for_element(driver, By.ID, "email")
        password_input = wait_for_element(driver, By.ID, "password")
        login_button = wait_for_element(driver, By.ID, "login-button")
        email_input.clear()
        email_input.send_keys("admin@libreria.com")
        password_input.clear()
        password_input.send_keys("admin123")
        driver.save_screenshot('screenshots/login_filled_form.png')
        login_button.click()
        
        try:
            WebDriverWait(driver, 5).until(
                EC.url_contains("index.php")
            )
            driver.save_screenshot('screenshots/login_successful.png')
            assert "index.php" in driver.current_url, "No se redirigió correctamente después del inicio de sesión"
        except TimeoutException:
            driver.save_screenshot('screenshots/login_failed_redirect.png')
            assert False, "No se redirigió a la página principal después del inicio de sesión"

    def test_login_invalid_credentials(self, login_page, screenshot_on_failure):
        driver = login_page
        email_input = wait_for_element(driver, By.ID, "email")
        password_input = wait_for_element(driver, By.ID, "password")
        login_button = wait_for_element(driver, By.ID, "login-button")
        email_input.clear()
        email_input.send_keys("usuario_incorrecto@ejemplo.com")
        password_input.clear()
        password_input.send_keys("contraseña_incorrecta")
        driver.save_screenshot('screenshots/login_invalid_credentials_form.png')
        login_button.click()
        
        try:
            error_message = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "alert-danger"))
            )
            driver.save_screenshot('screenshots/login_invalid_credentials_error.png')
            assert "credenciales inválidas" in error_message.text.lower(), "El mensaje de error no es el esperado"
            assert "login.html" in driver.current_url, "Se redirigió incorrectamente a pesar de credenciales inválidas"
        except TimeoutException:
            driver.save_screenshot('screenshots/login_invalid_credentials_no_error.png')
            assert False, "No se mostró mensaje de error con credenciales inválidas"

    def test_login_empty_fields(self, login_page, screenshot_on_failure):
        driver = login_page
        email_input = wait_for_element(driver, By.ID, "email")
        password_input = wait_for_element(driver, By.ID, "password")
        login_button = wait_for_element(driver, By.ID, "login-button")
        email_input.clear()
        password_input.clear()
        driver.save_screenshot('screenshots/login_empty_fields_form.png')
        login_button.click()
        
        time.sleep(1)
        driver.save_screenshot('screenshots/login_empty_fields_validation.png')
        email_validation = check_element_exists(driver, By.CSS_SELECTOR, "#email:invalid") or \
                          check_element_exists(driver, By.CSS_SELECTOR, "#email.is-invalid") or \
                          check_element_exists(driver, By.CSS_SELECTOR, "#email ~ .invalid-feedback:not([style*='display: none'])")
        password_validation = check_element_exists(driver, By.CSS_SELECTOR, "#password:invalid") or \
                             check_element_exists(driver, By.CSS_SELECTOR, "#password.is-invalid") or \
                             check_element_exists(driver, By.CSS_SELECTOR, "#password ~ .invalid-feedback:not([style*='display: none'])")
        assert email_validation, "No se mostró validación para el campo de correo electrónico vacío"
        assert password_validation, "No se mostró validación para el campo de contraseña vacío"
        assert "login.html" in driver.current_url, "Se redirigió incorrectamente a pesar de campos vacíos"

    def test_login_max_length_email(self, login_page, screenshot_on_failure):
        driver = login_page
        email_input = wait_for_element(driver, By.ID, "email")
        password_input = wait_for_element(driver, By.ID, "password")
        login_button = wait_for_element(driver, By.ID, "login-button")
        long_email = "a" * 240 + "@example.com"
        email_input.clear()
        email_input.send_keys(long_email)
        password_input.clear()
        password_input.send_keys("admin123")
        driver.save_screenshot('screenshots/login_max_length_email_form.png')
        login_button.click()
        
        try:
            error_message = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "alert-danger"))
            )
            driver.save_screenshot('screenshots/login_max_length_email_error.png')
            assert "credenciales inválidas" in error_message.text.lower(), "El mensaje de error no es el esperado"
            assert "login.html" in driver.current_url, "Se redirigió incorrectamente con email de longitud máxima"
        except TimeoutException:
            if "index.php" in driver.current_url:
                driver.save_screenshot('screenshots/login_max_length_email_accepted.png')
                assert False, "El sistema aceptó un email muy largo, lo que podría ser un problema de seguridad"
            else:
                driver.save_screenshot('screenshots/login_max_length_email_no_response.png')
                assert False, "No hubo respuesta del sistema al intentar iniciar sesión con email de longitud máxima"

    def test_login_xss_attempt(self, login_page, screenshot_on_failure):
        driver = login_page
        email_input = wait_for_element(driver, By.ID, "email")
        password_input = wait_for_element(driver, By.ID, "password")
        login_button = wait_for_element(driver, By.ID, "login-button")
        xss_payload = '<script>alert("XSS")</script>@example.com'
        email_input.clear()
        email_input.send_keys(xss_payload)
        password_input.clear()
        password_input.send_keys("password123")
        driver.save_screenshot('screenshots/login_xss_attempt_form.png')
        login_button.click()
        
        time.sleep(1)
        try:
            alert_text = get_alert_text(driver)
            driver.save_screenshot('screenshots/login_xss_alert_present.png')
            assert False, f"Vulnerabilidad XSS detectada: {alert_text}"
        except:
            pass
        driver.save_screenshot('screenshots/login_xss_attempt_result.png')
        error_visible = check_element_exists(driver, By.CLASS_NAME, "alert-danger") or \
                       check_element_exists(driver, By.CSS_SELECTOR, "#email:invalid") or \
                       check_element_exists(driver, By.CSS_SELECTOR, "#email.is-invalid")
        assert error_visible, "El sistema no mostró un error al intentar una inyección XSS"
        assert "login.html" in driver.current_url, "Se redirigió incorrectamente después de un intento de XSS"