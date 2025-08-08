import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.helpers import wait_for_element, check_element_exists, generate_random_string, scroll_to_element, click_element


class TestAutoresCRUD:
    """
    Pruebas para la funcionalidad CRUD (Crear, Leer, Actualizar, Eliminar) de autores.
    """

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        """
        Configuración previa para todas las pruebas de esta clase.
        Navega a la página de administración de autores y verifica que se haya cargado correctamente.
        """
        # Primero iniciar sesión
        driver.get("http://localhost/proyecto%20final%20pw/app/api/login.html")
        
        # Esperar a que cargue la página de login
        wait_for_element(driver, By.ID, "email")
        
        # Ingresar credenciales válidas
        driver.find_element(By.ID, "email").send_keys("admin@libreria.com")
        driver.find_element(By.ID, "password").send_keys("admin123")
        driver.find_element(By.ID, "login-button").click()
        
        # Esperar redirección
        WebDriverWait(driver, 5).until(EC.url_contains("index.php"))
        
        # Navegar a la página de administración de autores
        driver.get("http://localhost/proyecto%20final%20pw/app/api/admin/autores.html")
        
        # Esperar a que cargue la tabla de autores
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "autores-table-body"))
            )
        except TimeoutException:
            pytest.fail("No se pudo cargar la página de administración de autores")

    def test_crear_autor_exitoso(self, driver, screenshot_on_failure):
        """
        Historia de usuario: Como administrador, quiero poder crear nuevos autores
        para ampliar el catálogo de la librería.
        
        Prueba del camino feliz: Verifica que se pueda crear un nuevo autor
        con todos los campos requeridos.
        """
        # Tomar captura de pantalla inicial
        driver.save_screenshot('screenshots/autores_crud_inicial.png')
        
        # Hacer clic en el botón "Nuevo Autor"
        nuevo_autor_btn = wait_for_element(driver, By.ID, "btnNuevoAutor")
        nuevo_autor_btn.click()
        
        # Esperar a que se abra el modal
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "autorModal"))
        )
        
        # Generar datos aleatorios para el autor
        nombre = f"Autor de Prueba {generate_random_string(5)}"
        nacionalidad = "Colombia"
        biografia = f"Biografía de prueba para {nombre}. Generada automáticamente para pruebas de Selenium."
        
        # Llenar el formulario
        driver.find_element(By.ID, "autor-nombre").send_keys(nombre)
        driver.find_element(By.ID, "autor-nacionalidad").send_keys(nacionalidad)
        driver.find_element(By.ID, "autor-biografia").send_keys(biografia)
        
        # Tomar captura de pantalla del formulario lleno
        driver.save_screenshot('screenshots/autores_crud_form_lleno.png')
        
        # Hacer clic en el botón Guardar
        guardar_btn = driver.find_element(By.ID, "btnGuardarAutor")
        guardar_btn.click()
        
        # Esperar a que se cierre el modal y aparezca el mensaje de éxito
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.ID, "autorModal"))
        )
        
        # Verificar que aparezca el mensaje de éxito
        alert = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        
        # Tomar captura de pantalla del resultado
        driver.save_screenshot('screenshots/autores_crud_creacion_exitosa.png')
        
        # Verificar que el mensaje de éxito contenga el nombre del autor
        assert nombre in alert.text, f"El mensaje de éxito no contiene el nombre del autor: {nombre}"
        
        # Buscar el autor creado en la tabla
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys(nombre)
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        # Esperar a que se actualice la tabla
        time.sleep(1)
        
        # Tomar captura de pantalla de la búsqueda
        driver.save_screenshot('screenshots/autores_crud_busqueda_autor_creado.png')
        
        # Verificar que el autor aparezca en la tabla
        table_body = driver.find_element(By.ID, "autores-table-body")
        assert nombre in table_body.text, f"El autor '{nombre}' no aparece en la tabla después de crearlo"

    def test_editar_autor_exitoso(self, driver, screenshot_on_failure):
        """
        Historia de usuario: Como administrador, quiero poder editar los autores existentes
        para mantener la información actualizada.
        
        Prueba del camino feliz: Verifica que se pueda editar un autor existente.
        """
        # Esperar a que la tabla de autores esté cargada
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#autores-table-body tr"))
        )
        
        # Tomar captura de pantalla inicial
        driver.save_screenshot('screenshots/autores_crud_editar_inicial.png')
        
        # Buscar el primer botón de editar en la tabla
        edit_buttons = driver.find_elements(By.CSS_SELECTOR, "button.btn-warning")
        if not edit_buttons:
            pytest.fail("No se encontraron autores para editar")
        
        # Hacer clic en el primer botón de editar
        edit_buttons[0].click()
        
        # Esperar a que se abra el modal
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "autorModal"))
        )
        
        # Generar un nuevo nombre para el autor
        nuevo_nombre = f"Autor Editado {generate_random_string(5)}"
        nueva_nacionalidad = "Argentina"
        
        # Modificar el nombre y la nacionalidad
        nombre_input = driver.find_element(By.ID, "autor-nombre")
        nombre_input.clear()
        nombre_input.send_keys(nuevo_nombre)
        
        nacionalidad_input = driver.find_element(By.ID, "autor-nacionalidad")
        nacionalidad_input.clear()
        nacionalidad_input.send_keys(nueva_nacionalidad)
        
        # Tomar captura de pantalla del formulario de edición
        driver.save_screenshot('screenshots/autores_crud_form_edicion.png')
        
        # Hacer clic en el botón Guardar
        guardar_btn = driver.find_element(By.ID, "btnGuardarAutor")
        guardar_btn.click()
        
        # Esperar a que se cierre el modal y aparezca el mensaje de éxito
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.ID, "autorModal"))
        )
        
        # Verificar que aparezca el mensaje de éxito
        alert = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        
        # Tomar captura de pantalla del resultado
        driver.save_screenshot('screenshots/autores_crud_edicion_exitosa.png')
        
        # Verificar que el mensaje de éxito contenga el nombre del autor
        assert nuevo_nombre in alert.text, f"El mensaje de éxito no contiene el nombre del autor editado: {nuevo_nombre}"
        
        # Buscar el autor editado en la tabla
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys(nuevo_nombre)
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        # Esperar a que se actualice la tabla
        time.sleep(1)
        
        # Tomar captura de pantalla de la búsqueda
        driver.save_screenshot('screenshots/autores_crud_busqueda_autor_editado.png')
        
        # Verificar que el autor aparezca en la tabla con el nuevo nombre
        table_body = driver.find_element(By.ID, "autores-table-body")
        assert nuevo_nombre in table_body.text, f"El autor '{nuevo_nombre}' no aparece en la tabla después de editarlo"
        assert nueva_nacionalidad in table_body.text, f"La nueva nacionalidad '{nueva_nacionalidad}' no aparece en la tabla después de editar"

    def test_eliminar_autor_exitoso(self, driver, screenshot_on_failure):
        """
        Historia de usuario: Como administrador, quiero poder eliminar autores
        para mantener el catálogo actualizado.
        
        Prueba del camino feliz: Verifica que se pueda eliminar un autor existente.
        """
        # Esperar a que la tabla de autores esté cargada
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#autores-table-body tr"))
        )
        
        # Tomar captura de pantalla inicial
        driver.save_screenshot('screenshots/autores_crud_eliminar_inicial.png')
        
        # Obtener el número de autores antes de eliminar
        filas_antes = len(driver.find_elements(By.CSS_SELECTOR, "#autores-table-body tr"))
        
        # Buscar el primer botón de eliminar en la tabla
        delete_buttons = driver.find_elements(By.CSS_SELECTOR, "button.btn-danger")
        if not delete_buttons:
            pytest.fail("No se encontraron autores para eliminar")
        
        # Obtener el nombre del autor a eliminar (está en la misma fila que el botón)
        fila = delete_buttons[0].find_element(By.XPATH, "./ancestor::tr")
        nombre_autor = fila.find_element(By.XPATH, "./td[2]").text
        
        # Hacer clic en el primer botón de eliminar
        delete_buttons[0].click()
        
        # Esperar a que se abra el modal de confirmación
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "deleteModal"))
        )
        
        # Verificar que el modal muestre el nombre del autor a eliminar
        nombre_en_modal = driver.find_element(By.ID, "delete-autor-nombre").text
        assert nombre_autor == nombre_en_modal, f"El nombre en el modal ({nombre_en_modal}) no coincide con el autor a eliminar ({nombre_autor})"
        
        # Tomar captura de pantalla del modal de confirmación
        driver.save_screenshot('screenshots/autores_crud_confirmar_eliminacion.png')
        
        # Hacer clic en el botón Eliminar del modal
        confirmar_btn = driver.find_element(By.ID, "btnConfirmarEliminar")
        confirmar_btn.click()
        
        # Esperar a que se cierre el modal y aparezca el mensaje de éxito
        WebDriverWait(driver, 5).until(
            EC.invisibility_of_element_located((By.ID, "deleteModal"))
        )
        
        # Verificar que aparezca el mensaje de éxito
        alert = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        
        # Tomar captura de pantalla del resultado
        driver.save_screenshot('screenshots/autores_crud_eliminacion_exitosa.png')
        
        # Verificar que el mensaje de éxito contenga el nombre del autor
        assert nombre_autor in alert.text, f"El mensaje de éxito no contiene el nombre del autor eliminado: {nombre_autor}"
        
        # Verificar que el número de autores haya disminuido
        filas_despues = len(driver.find_elements(By.CSS_SELECTOR, "#autores-table-body tr"))
        
        # Si solo hay una fila y contiene un mensaje de "No se encontraron autores", consideramos que no hay autores
        if filas_despues == 1:
            mensaje_no_autores = driver.find_element(By.CSS_SELECTOR, "#autores-table-body tr td").text
            if "No se encontraron autores" in mensaje_no_autores:
                filas_despues = 0
        
        assert filas_despues < filas_antes, f"El número de autores no disminuyó después de eliminar (antes: {filas_antes}, después: {filas_despues})"

    def test_crear_autor_campos_invalidos(self, driver, screenshot_on_failure):
        """
        Historia de usuario: Como sistema, quiero validar los datos ingresados
        para garantizar la integridad de la información.
        
        Prueba negativa: Verifica que se muestren mensajes de validación cuando
        se intenta crear un autor con campos inválidos.
        """
        # Hacer clic en el botón "Nuevo Autor"
        nuevo_autor_btn = wait_for_element(driver, By.ID, "btnNuevoAutor")
        nuevo_autor_btn.click()
        
        # Esperar a que se abra el modal
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "autorModal"))
        )
        
        # Llenar solo algunos campos y dejar otros vacíos o con valores inválidos
        driver.find_element(By.ID, "autor-nombre").send_keys("A")  # Nombre muy corto
        driver.find_element(By.ID, "autor-nacionalidad").send_keys("N")  # Nacionalidad muy corta
        
        # Tomar captura de pantalla del formulario con datos inválidos
        driver.save_screenshot('screenshots/autores_crud_form_invalido.png')
        
        # Hacer clic en el botón Guardar
        guardar_btn = driver.find_element(By.ID, "btnGuardarAutor")
        guardar_btn.click()
        
        # Esperar a que se muestren los mensajes de validación
        time.sleep(1)
        
        # Tomar captura de pantalla de los mensajes de validación
        driver.save_screenshot('screenshots/autores_crud_validacion_campos.png')
        
        # Verificar que el modal siga abierto (no se debería cerrar con errores de validación)
        assert driver.find_element(By.ID, "autorModal").is_displayed(), "El modal se cerró a pesar de tener campos inválidos"
        
        # Verificar que se muestren mensajes de validación
        form = driver.find_element(By.ID, "autorForm")
        assert "was-validated" in form.get_attribute("class"), "El formulario no muestra la clase de validación"
        
        # Verificar que al menos un campo tenga la clase is-invalid o el atributo :invalid
        invalid_fields = driver.find_elements(By.CSS_SELECTOR, ".is-invalid, :invalid")
        assert len(invalid_fields) > 0, "No se encontraron campos marcados como inválidos"

    def test_crear_autor_biografia_maxima(self, driver, screenshot_on_failure):
        """
        Historia de usuario: Como sistema, quiero validar que los datos ingresados
        cumplan con los límites establecidos para garantizar la integridad de los datos.
        
        Prueba de límites: Verifica el comportamiento del sistema cuando se ingresa
        una biografía con la longitud máxima permitida.
        """
        # Hacer clic en el botón "Nuevo Autor"
        nuevo_autor_btn = wait_for_element(driver, By.ID, "btnNuevoAutor")
        nuevo_autor_btn.click()
        
        # Esperar a que se abra el modal
        modal = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "autorModal"))
        )
        
        # Generar una biografía con la longitud máxima (500 caracteres según el atributo maxlength)
        biografia_maxima = "B" * 500
        
        # Llenar el formulario con datos válidos y la biografía máxima
        driver.find_element(By.ID, "autor-nombre").send_keys("Autor de Prueba Límite")
        driver.find_element(By.ID, "autor-nacionalidad").send_keys("España")
        driver.find_element(By.ID, "autor-biografia").send_keys(biografia_maxima)
        
        # Tomar captura de pantalla del formulario con biografía máxima
        driver.save_screenshot('screenshots/autores_crud_form_biografia_maxima.png')
        
        # Hacer clic en el botón Guardar
        guardar_btn = driver.find_element(By.ID, "btnGuardarAutor")
        guardar_btn.click()
        
        # Esperar a que se cierre el modal y aparezca el mensaje de éxito
        try:
            WebDriverWait(driver, 5).until(
                EC.invisibility_of_element_located((By.ID, "autorModal"))
            )
            
            # Verificar que aparezca el mensaje de éxito
            alert = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "alert-success"))
            )
            
            # Tomar captura de pantalla del resultado
            driver.save_screenshot('screenshots/autores_crud_biografia_maxima_exitoso.png')
            
            # Verificar que el mensaje de éxito contenga el nombre del autor
            assert "Autor de Prueba Límite" in alert.text, "El mensaje de éxito no contiene el nombre del autor"
            
            # La prueba pasa si se acepta la biografía máxima
            assert True
        except TimeoutException:
            # Si el modal no se cierra, verificar si hay mensajes de error
            driver.save_screenshot('screenshots/autores_crud_biografia_maxima_error.png')
            
            # Verificar si hay mensajes de validación
            form = driver.find_element(By.ID, "autorForm")
            if "was-validated" in form.get_attribute("class"):
                biografia_input = driver.find_element(By.ID, "autor-biografia")
                assert "is-invalid" in biografia_input.get_attribute("class"), "El campo de biografía no está marcado como inválido a pesar de tener la longitud máxima"
                pytest.fail("El sistema rechazó una biografía con la longitud máxima permitida (500 caracteres)")
            else:
                pytest.fail("El sistema no procesó el formulario y no mostró mensajes de validación")