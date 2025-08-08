import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.helpers import wait_for_element, check_element_exists, generate_random_string, scroll_to_element, click_element


class TestLibrosCRUD:

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        driver.get("http://localhost/proyecto%20final%20pw/app/api/login.html")
        
        wait_for_element(driver, By.ID, "email")
        
        driver.find_element(By.ID, "email").send_keys("admin@libreria.com")
        driver.find_element(By.ID, "password").send_keys("admin123")
        driver.find_element(By.ID, "login-button").click()
        
        WebDriverWait(driver, 5).until(EC.url_contains("index.php"))
        
        driver.get("http://localhost/proyecto%20final%20pw/app/api/admin/libros.html")
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "libros-table-body"))
            )
        except TimeoutException:
            pytest.fail("No se pudo cargar la página de administración de libros")

    def test_crear_libro_exitoso(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/libros_crud_inicial.png')
        
        nuevo_libro_btn = wait_for_element(driver, By.ID, "btnNuevoLibro")
        nuevo_libro_btn.click()
        
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "libroModal"))
        )
        
        titulo = f"Libro de Prueba {generate_random_string(5)}"
        isbn = f"978-84-{generate_random_string(6, numeric=True)}"
        precio = "29.99"
        descripcion = f"Descripción de prueba para el libro {titulo}. Generada automáticamente para pruebas de Selenium."
        
        driver.find_element(By.ID, "libro-titulo").send_keys(titulo)
        driver.find_element(By.ID, "libro-isbn").send_keys(isbn)
        
        autor_select = Select(driver.find_element(By.ID, "libro-autor"))
        autor_select.select_by_visible_text("Gabriel García Márquez")
        
        driver.find_element(By.ID, "libro-editorial").send_keys("Editorial de Prueba")
        
        categoria_select = Select(driver.find_element(By.ID, "libro-categoria"))
        categoria_select.select_by_visible_text("Novela")
        
        driver.find_element(By.ID, "libro-precio").send_keys(precio)
        driver.find_element(By.ID, "libro-descripcion").send_keys(descripcion)
        
        driver.save_screenshot('screenshots/libros_crud_form_lleno.png')
        
        guardar_btn = driver.find_element(By.ID, "btnGuardarLibro")
        guardar_btn.click()
        
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.ID, "libroModal"))
        )
        
        alert = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        
        driver.save_screenshot('screenshots/libros_crud_creacion_exitosa.png')
        
        assert titulo in alert.text, f"El mensaje de éxito no contiene el título del libro: {titulo}"
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys(titulo)
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        time.sleep(1)
        
        driver.save_screenshot('screenshots/libros_crud_busqueda_libro_creado.png')
        
        table_body = driver.find_element(By.ID, "libros-table-body")
        assert titulo in table_body.text, f"El libro '{titulo}' no aparece en la tabla después de crearlo"

    def test_editar_libro_exitoso(self, driver, screenshot_on_failure):
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#libros-table-body tr"))
        )
        
        driver.save_screenshot('screenshots/libros_crud_editar_inicial.png')
        
        edit_buttons = driver.find_elements(By.CSS_SELECTOR, "button.btn-warning")
        if not edit_buttons:
            pytest.fail("No se encontraron libros para editar")
        
        edit_buttons[0].click()
        
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "libroModal"))
        )
        
        nuevo_titulo = f"Libro Editado {generate_random_string(5)}"
        nuevo_precio = "39.99"
        
        titulo_input = driver.find_element(By.ID, "libro-titulo")
        titulo_input.clear()
        titulo_input.send_keys(nuevo_titulo)
        
        precio_input = driver.find_element(By.ID, "libro-precio")
        precio_input.clear()
        precio_input.send_keys(nuevo_precio)
        
        driver.save_screenshot('screenshots/libros_crud_form_edicion.png')
        
        guardar_btn = driver.find_element(By.ID, "btnGuardarLibro")
        guardar_btn.click()
        
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.ID, "libroModal"))
        )
        
        alert = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        
        driver.save_screenshot('screenshots/libros_crud_edicion_exitosa.png')
        
        assert nuevo_titulo in alert.text, f"El mensaje de éxito no contiene el título del libro editado: {nuevo_titulo}"
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys(nuevo_titulo)
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        time.sleep(1)
        
        driver.save_screenshot('screenshots/libros_crud_busqueda_libro_editado.png')
        
        table_body = driver.find_element(By.ID, "libros-table-body")
        assert nuevo_titulo in table_body.text, f"El libro '{nuevo_titulo}' no aparece en la tabla después de editarlo"
        assert nuevo_precio in table_body.text, f"El nuevo precio '{nuevo_precio}' no aparece en la tabla después de editar"

    def test_eliminar_libro_exitoso(self, driver, screenshot_on_failure):
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#libros-table-body tr"))
        )
        
        driver.save_screenshot('screenshots/libros_crud_eliminar_inicial.png')
        
        filas_antes = len(driver.find_elements(By.CSS_SELECTOR, "#libros-table-body tr"))
        
        delete_buttons = driver.find_elements(By.CSS_SELECTOR, "button.btn-danger")
        if not delete_buttons:
            pytest.fail("No se encontraron libros para eliminar")
        
        fila = delete_buttons[0].find_element(By.XPATH, "./ancestor::tr")
        titulo_libro = fila.find_element(By.XPATH, "./td[2]").text
        
        delete_buttons[0].click()
        
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "deleteModal"))
        )
        
        titulo_en_modal = driver.find_element(By.ID, "delete-libro-titulo").text
        assert titulo_libro == titulo_en_modal, f"El título en el modal ({titulo_en_modal}) no coincide con el libro a eliminar ({titulo_libro})"
        
        driver.save_screenshot('screenshots/libros_crud_confirmar_eliminacion.png')
        
        confirmar_btn = driver.find_element(By.ID, "btnConfirmarEliminar")
        confirmar_btn.click()
        
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.ID, "deleteModal"))
        )
        
        alert = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        
        driver.save_screenshot('screenshots/libros_crud_eliminacion_exitosa.png')
        
        assert titulo_libro in alert.text, f"El mensaje de éxito no contiene el título del libro eliminado: {titulo_libro}"
        
        filas_despues = len(driver.find_elements(By.CSS_SELECTOR, "#libros-table-body tr"))
        
        if filas_despues == 1:
            mensaje_no_libros = driver.find_element(By.CSS_SELECTOR, "#libros-table-body tr td").text
            if "No se encontraron libros" in mensaje_no_libros:
                filas_despues = 0
        
        assert filas_despues < filas_antes, f"El número de libros no disminuyó después de eliminar (antes: {filas_antes}, después: {filas_despues})"

    def test_crear_libro_campos_invalidos(self, driver, screenshot_on_failure):
        nuevo_libro_btn = wait_for_element(driver, By.ID, "btnNuevoLibro")
        nuevo_libro_btn.click()
        
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "libroModal"))
        )
        
        driver.find_element(By.ID, "libro-titulo").send_keys("T")  
        driver.find_element(By.ID, "libro-isbn").send_keys("123")  
        driver.find_element(By.ID, "libro-editorial").send_keys("E")
        driver.find_element(By.ID, "libro-precio").send_keys("-10")  
        
        driver.save_screenshot('screenshots/libros_crud_form_invalido.png')
        
        guardar_btn = driver.find_element(By.ID, "btnGuardarLibro")
        guardar_btn.click()
        
        time.sleep(1)
        
        driver.save_screenshot('screenshots/libros_crud_validacion_campos.png')
        
        assert driver.find_element(By.ID, "libroModal").is_displayed(), "El modal se cerró a pesar de tener campos inválidos"
        
        form = driver.find_element(By.ID, "libroForm")
        assert "was-validated" in form.get_attribute("class"), "El formulario no muestra la clase de validación"
        
        invalid_fields = driver.find_elements(By.CSS_SELECTOR, ".is-invalid, :invalid")
        assert len(invalid_fields) > 0, "No se encontraron campos marcados como inválidos"

    def test_crear_libro_titulo_maximo(self, driver, screenshot_on_failure):
        nuevo_libro_btn = wait_for_element(driver, By.ID, "btnNuevoLibro")
        nuevo_libro_btn.click()
        
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "libroModal"))
        )
        
        titulo_maximo = "T" * 100
        
        driver.find_element(By.ID, "libro-titulo").send_keys(titulo_maximo)
        driver.find_element(By.ID, "libro-isbn").send_keys("978-84-123456-7")
        
        autor_select = Select(driver.find_element(By.ID, "libro-autor"))
        autor_select.select_by_index(1)  
        
        driver.find_element(By.ID, "libro-editorial").send_keys("Editorial de Prueba")
        
        categoria_select = Select(driver.find_element(By.ID, "libro-categoria"))
        categoria_select.select_by_index(1)  
        
        driver.find_element(By.ID, "libro-precio").send_keys("29.99")
        driver.find_element(By.ID, "libro-descripcion").send_keys("Descripción de prueba para el libro con título máximo.")
        
        driver.save_screenshot('screenshots/libros_crud_form_titulo_maximo.png')
        
        guardar_btn = driver.find_element(By.ID, "btnGuardarLibro")
        guardar_btn.click()
        
        try:
            WebDriverWait(driver, 5).until(
                EC.invisibility_of_element_located((By.ID, "libroModal"))
            )
            
            alert = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
            )
            
            driver.save_screenshot('screenshots/libros_crud_titulo_maximo_exitoso.png')
            
            assert titulo_maximo[:20] in alert.text, f"El mensaje de éxito no contiene el inicio del título del libro: {titulo_maximo[:20]}"
            
            assert True
        except TimeoutException:
            driver.save_screenshot('screenshots/libros_crud_titulo_maximo_error.png')
            
            form = driver.find_element(By.ID, "libroForm")
            if "was-validated" in form.get_attribute("class"):
                titulo_input = driver.find_element(By.ID, "libro-titulo")
                assert "is-invalid" in titulo_input.get_attribute("class"), "El campo de título no está marcado como inválido a pesar de tener la longitud máxima"
                pytest.fail("El sistema rechazó un título con la longitud máxima permitida (100 caracteres)")
            else:
                pytest.fail("El sistema no procesó el formulario y no mostró mensajes de validación")