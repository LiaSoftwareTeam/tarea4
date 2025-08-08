import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.helpers import wait_for_element, check_element_exists, scroll_to_element, click_element


class TestLibrosVisualizacion:

    @pytest.fixture(autouse=True)
    def setup(self, driver, books_page):
        books_page()
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "libro-card"))
            )
        except TimeoutException:
            pytest.fail("No se pudo cargar la página de libros")

    def test_visualizacion_libros(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/libros_visualizacion_inicial.png')
        
        libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
        assert len(libro_cards) > 0, "No se muestran libros en la página"
        
        primer_libro = libro_cards[0]
        
        assert check_element_exists(primer_libro, By.CLASS_NAME, "libro-titulo"), "El libro no muestra el título"
        
        assert check_element_exists(primer_libro, By.CLASS_NAME, "libro-autor"), "El libro no muestra el autor"
        
        assert check_element_exists(primer_libro, By.CLASS_NAME, "libro-precio"), "El libro no muestra el precio"
        
        assert check_element_exists(primer_libro, By.CLASS_NAME, "libro-imagen") or check_element_exists(primer_libro, By.TAG_NAME, "img"), "El libro no muestra la imagen"
        
        driver.save_screenshot('screenshots/libros_visualizacion_cards.png')

    def test_detalles_libro(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/libros_detalles_inicial.png')
        
        libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
        assert len(libro_cards) > 0, "No se muestran libros en la página"
        
        detalles_buttons = libro_cards[0].find_elements(By.CSS_SELECTOR, ".btn-primary, .btn-info, [data-toggle='modal'], .ver-detalles")
        
        if not detalles_buttons:
            click_element(driver, libro_cards[0])
        else:
            click_element(driver, detalles_buttons[0])
        
        try:
            modal = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "modal"))
            )
            
            driver.save_screenshot('screenshots/libros_detalles_modal.png')
            
            assert check_element_exists(modal, By.CLASS_NAME, "modal-title") or check_element_exists(modal, By.TAG_NAME, "h5"), "El modal no muestra el título del libro"
            
            modal_body = modal.find_element(By.CLASS_NAME, "modal-body")
            assert len(modal_body.text) > 0, "El modal no muestra información detallada del libro"
            
        except TimeoutException:
            try:
                WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.ID, "libro-detalle"))
                )
                
                driver.save_screenshot('screenshots/libros_detalles_pagina.png')
                
                assert check_element_exists(driver, By.ID, "libro-titulo") or check_element_exists(driver, By.TAG_NAME, "h1") or check_element_exists(driver, By.TAG_NAME, "h2"), "La página no muestra el título del libro"
                
                assert check_element_exists(driver, By.ID, "libro-descripcion") or check_element_exists(driver, By.CLASS_NAME, "descripcion"), "La página no muestra la descripción del libro"
                
            except TimeoutException:
                pytest.fail("No se pudo abrir el modal ni la página de detalles del libro")

    def test_filtrar_por_categoria(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/libros_filtro_inicial.png')
        
        filtros = driver.find_elements(By.CSS_SELECTOR, ".filtro-categoria, #categoria-select, .dropdown-categoria, .nav-categoria")
        
        if not filtros:
            filtros = driver.find_elements(By.CSS_SELECTOR, ".categorias a, .sidebar a, .nav-item a")
        
        if not filtros:
            pytest.skip("No se encontraron filtros de categoría en la página")
        
        libros_antes = len(driver.find_elements(By.CLASS_NAME, "libro-card"))
        
        scroll_to_element(driver, filtros[0])
        filtros[0].click()
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/libros_filtro_aplicado.png')
        
        libros_despues = len(driver.find_elements(By.CLASS_NAME, "libro-card"))
        
        if libros_despues != libros_antes:
            assert True, "El filtro funcionó correctamente (cambió el número de libros mostrados)"
        else:
            categoria_seleccionada = filtros[0].text.strip()
            
            libro_categorias = driver.find_elements(By.CLASS_NAME, "libro-categoria")
            if libro_categorias:
                categorias_texto = [categoria.text for categoria in libro_categorias]
                assert any(categoria_seleccionada in categoria for categoria in categorias_texto), f"Los libros mostrados no pertenecen a la categoría seleccionada: {categoria_seleccionada}"
            else:
                pytest.skip("No se puede verificar si los libros pertenecen a la categoría seleccionada")

    def test_ordenar_libros(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/libros_ordenar_inicial.png')
        
        ordenamiento = driver.find_elements(By.CSS_SELECTOR, ".ordenar-select, #orden-select, .dropdown-orden")
        
        if not ordenamiento:
            ordenamiento = driver.find_elements(By.CSS_SELECTOR, ".ordenar-precio, .sort-price, .btn-sort")
        
        if not ordenamiento:
            pytest.skip("No se encontraron opciones de ordenamiento en la página")
        
        precio_elementos = driver.find_elements(By.CLASS_NAME, "libro-precio")
        if not precio_elementos:
            pytest.skip("No se encontraron elementos de precio para verificar el ordenamiento")
        
        precios_antes = []
        for precio in precio_elementos:
            texto_precio = precio.text.strip()
            digitos = ''.join(c for c in texto_precio if c.isdigit() or c == '.')
            try:
                precios_antes.append(float(digitos))
            except ValueError:
                pass
        
        if not precios_antes:
            pytest.skip("No se pudieron extraer valores numéricos de los precios")
        
        scroll_to_element(driver, ordenamiento[0])
        ordenamiento[0].click()
        
        if ordenamiento[0].tag_name.lower() == "select":
            opciones = ordenamiento[0].find_elements(By.TAG_NAME, "option")
            for opcion in opciones:
                if "precio" in opcion.text.lower():
                    opcion.click()
                    break
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/libros_ordenar_aplicado.png')
        
        precio_elementos = driver.find_elements(By.CLASS_NAME, "libro-precio")
        precios_despues = []
        for precio in precio_elementos:
            texto_precio = precio.text.strip()
            digitos = ''.join(c for c in texto_precio if c.isdigit() or c == '.')
            try:
                precios_despues.append(float(digitos))
            except ValueError:
                pass
        
        if not precios_despues:
            pytest.skip("No se pudieron extraer valores numéricos de los precios después de ordenar")
        is_ascending = all(precios_despues[i] <= precios_despues[i+1] for i in range(len(precios_despues)-1))
        is_descending = all(precios_despues[i] >= precios_despues[i+1] for i in range(len(precios_despues)-1))
        
        assert is_ascending or is_descending, "Los libros no están ordenados por precio"

    def test_paginacion_libros(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/libros_paginacion_inicial.png')
        
        pagination_elements = driver.find_elements(By.CLASS_NAME, "pagination")
        
        if not pagination_elements:
            pagination_elements = driver.find_elements(By.CSS_SELECTOR, ".paginacion, .page-navigation, .nav-pages")
        
        if not pagination_elements or len(pagination_elements) == 0:
            pytest.skip("No hay paginación en la página de libros")
        
        libro_titulos_pagina1 = [titulo.text for titulo in driver.find_elements(By.CLASS_NAME, "libro-titulo")]
        
        pagination = pagination_elements[0]
        next_page_links = pagination.find_elements(By.XPATH, ".//a[contains(text(), '2') or contains(text(), 'Siguiente')]")
        
        if not next_page_links or len(next_page_links) == 0:
            pytest.skip("No hay enlace a la siguiente página")
        
        next_page_link = next_page_links[0]
        scroll_to_element(driver, next_page_link)
        next_page_link.click()
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/libros_paginacion_pagina2.png')
        
        libro_titulos_pagina2 = [titulo.text for titulo in driver.find_elements(By.CLASS_NAME, "libro-titulo")]
        
        assert libro_titulos_pagina1 != libro_titulos_pagina2, "Los libros de la segunda página son iguales a los de la primera"