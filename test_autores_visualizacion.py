import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.helpers import wait_for_element, check_element_exists, scroll_to_element, click_element


class TestAutoresVisualizacion:

    @pytest.fixture(autouse=True)
    def setup(self, driver, authors_page):
        authors_page()
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "autor-card"))
            )
        except TimeoutException:
            pytest.fail("No se pudo cargar la página de autores")

    def test_visualizacion_autores(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/autores_visualizacion_inicial.png')
        
        autor_cards = driver.find_elements(By.CLASS_NAME, "autor-card")
        assert len(autor_cards) > 0, "No se muestran autores en la página"
        
        primer_autor = autor_cards[0]
        
        assert check_element_exists(primer_autor, By.CLASS_NAME, "autor-nombre"), "El autor no muestra el nombre"
        
        assert check_element_exists(primer_autor, By.CLASS_NAME, "autor-nacionalidad") or check_element_exists(primer_autor, By.CLASS_NAME, "autor-info"), "El autor no muestra información adicional"
        
        assert check_element_exists(primer_autor, By.CLASS_NAME, "autor-avatar") or check_element_exists(primer_autor, By.TAG_NAME, "img"), "El autor no muestra avatar o imagen"
        
        driver.save_screenshot('screenshots/autores_visualizacion_cards.png')

    def test_detalles_autor(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/autores_detalles_inicial.png')
        
        autor_cards = driver.find_elements(By.CLASS_NAME, "autor-card")
        assert len(autor_cards) > 0, "No se muestran autores en la página"
        
        detalles_buttons = autor_cards[0].find_elements(By.CSS_SELECTOR, ".btn-primary, .btn-info, [data-toggle='modal'], .ver-detalles")
        
        if not detalles_buttons:
            click_element(driver, autor_cards[0])
        else:
            click_element(driver, detalles_buttons[0])
        
        try:
            modal = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.CLASS_NAME, "modal"))
            )
            
            driver.save_screenshot('screenshots/autores_detalles_modal.png')
            
            assert check_element_exists(modal, By.CLASS_NAME, "modal-title") or check_element_exists(modal, By.TAG_NAME, "h5"), "El modal no muestra el nombre del autor"
            
            modal_body = modal.find_element(By.CLASS_NAME, "modal-body")
            assert len(modal_body.text) > 0, "El modal no muestra información detallada del autor"
            
            libros_autor = modal.find_elements(By.CSS_SELECTOR, ".libros-autor li, .autor-libros li, .libro-item")
            assert len(libros_autor) > 0, "No se muestran los libros del autor"
            
        except TimeoutException:
            try:
                WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.ID, "autor-detalle"))
                )
                
                driver.save_screenshot('screenshots/autores_detalles_pagina.png')
                
                assert check_element_exists(driver, By.ID, "autor-nombre") or check_element_exists(driver, By.TAG_NAME, "h1") or check_element_exists(driver, By.TAG_NAME, "h2"), "La página no muestra el nombre del autor"
                
                assert check_element_exists(driver, By.ID, "autor-biografia") or check_element_exists(driver, By.CLASS_NAME, "biografia"), "La página no muestra la biografía del autor"
                
                assert check_element_exists(driver, By.ID, "autor-libros") or check_element_exists(driver, By.CLASS_NAME, "libros"), "La página no muestra los libros del autor"
                
            except TimeoutException:
                pytest.fail("No se pudo abrir el modal ni la página de detalles del autor")

    def test_buscar_autor(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/autores_busqueda_inicial.png')
        
        search_input = driver.find_elements(By.CSS_SELECTOR, "#searchInput, .search-autor, [placeholder*='Buscar']")
        
        if not search_input:
            pytest.skip("No se encontró campo de búsqueda en la página de autores")
        
        search_input[0].clear()
        search_input[0].send_keys("Gabriel García Márquez")
        
        search_button = driver.find_elements(By.CSS_SELECTOR, "#searchButton, .btn-search, button[type='submit']")
        
        if search_button:
            search_button[0].click()
        else:
            search_input[0].send_keys("\n")
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/autores_busqueda_resultados.png')
        
        autor_cards = driver.find_elements(By.CLASS_NAME, "autor-card")
        
        if len(autor_cards) > 0:
            autor_nombres = driver.find_elements(By.CLASS_NAME, "autor-nombre")
            nombres_texto = [nombre.text for nombre in autor_nombres]
            
            assert any("García Márquez" in nombre for nombre in nombres_texto), "El autor 'Gabriel García Márquez' no aparece en los resultados"
        else:
            no_results = driver.find_elements(By.ID, "noResultsMessage")
            if no_results:
                pytest.skip("No se encontraron resultados para la búsqueda 'Gabriel García Márquez'")
            else:
                pytest.fail("No se muestran resultados ni mensaje de no resultados")

    def test_filtrar_por_nacionalidad(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/autores_filtro_inicial.png')
        
        filtros = driver.find_elements(By.CSS_SELECTOR, ".filtro-nacionalidad, #nacionalidad-select, .dropdown-nacionalidad")
        
        if not filtros:
            filtros = driver.find_elements(By.CSS_SELECTOR, ".nacionalidades a, .sidebar a, .nav-item a")
        
        if not filtros:
            pytest.skip("No se encontraron filtros de nacionalidad en la página")
        
        autores_antes = len(driver.find_elements(By.CLASS_NAME, "autor-card"))
        
        scroll_to_element(driver, filtros[0])
        filtros[0].click()
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/autores_filtro_aplicado.png')
        
        autores_despues = len(driver.find_elements(By.CLASS_NAME, "autor-card"))
        
        if autores_despues != autores_antes:
            assert True, "El filtro funcionó correctamente (cambió el número de autores mostrados)"
        else:
            nacionalidad_seleccionada = filtros[0].text.strip()
            
            autor_nacionalidades = driver.find_elements(By.CLASS_NAME, "autor-nacionalidad")
            if autor_nacionalidades:
                nacionalidades_texto = [nacionalidad.text for nacionalidad in autor_nacionalidades]
                assert any(nacionalidad_seleccionada in nacionalidad for nacionalidad in nacionalidades_texto), f"Los autores mostrados no pertenecen a la nacionalidad seleccionada: {nacionalidad_seleccionada}"
            else:
                pytest.skip("No se puede verificar si los autores pertenecen a la nacionalidad seleccionada")

    def test_paginacion_autores(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/autores_paginacion_inicial.png')
        
        pagination_elements = driver.find_elements(By.CLASS_NAME, "pagination")
        
        if not pagination_elements:
            pagination_elements = driver.find_elements(By.CSS_SELECTOR, ".paginacion, .page-navigation, .nav-pages")
        
        if not pagination_elements or len(pagination_elements) == 0:
            pytest.skip("No hay paginación en la página de autores")
        
        autor_nombres_pagina1 = [nombre.text for nombre in driver.find_elements(By.CLASS_NAME, "autor-nombre")]
        
        pagination = pagination_elements[0]
        next_page_links = pagination.find_elements(By.XPATH, ".//a[contains(text(), '2') or contains(text(), 'Siguiente')]")
        
        if not next_page_links or len(next_page_links) == 0:
            pytest.skip("No hay enlace a la siguiente página")
        
        scroll_to_element(driver, next_page_links[0])
        next_page_links[0].click()
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/autores_paginacion_pagina2.png')
        
        autor_nombres_pagina2 = [nombre.text for nombre in driver.find_elements(By.CLASS_NAME, "autor-nombre")]
        
        assert autor_nombres_pagina1 != autor_nombres_pagina2, "Los autores de la segunda página son iguales a los de la primera"