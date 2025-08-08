import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.helpers import wait_for_element, check_element_exists, generate_random_string, scroll_to_element, click_element


class TestBusqueda:

    @pytest.fixture(autouse=True)
    def setup(self, driver, home_page):
        home_page()
        
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "searchInput"))
            )
        except TimeoutException:
            pytest.fail("No se pudo cargar la barra de búsqueda en la página principal")

    def test_busqueda_libro_existente(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/busqueda_inicial.png')
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys("Cien años de soledad")
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "libro-card"))
        )
        
        driver.save_screenshot('screenshots/busqueda_libro_existente.png')
        
        libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
        assert len(libro_cards) > 0, "No se encontraron libros para la búsqueda 'Cien años de soledad'"
        
        libro_titulos = driver.find_elements(By.CLASS_NAME, "libro-titulo")
        titulos_texto = [titulo.text for titulo in libro_titulos]
        
        assert any("Cien años de soledad" in titulo for titulo in titulos_texto), "El libro 'Cien años de soledad' no aparece en los resultados"

    def test_busqueda_autor_existente(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/busqueda_inicial_autor.png')
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys("Gabriel García Márquez")
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "libro-card"))
        )
        
        driver.save_screenshot('screenshots/busqueda_autor_existente.png')
        
        libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
        assert len(libro_cards) > 0, "No se encontraron libros para la búsqueda 'Gabriel García Márquez'"
        
        libro_autores = driver.find_elements(By.CLASS_NAME, "libro-autor")
        autores_texto = [autor.text for autor in libro_autores]
        
        assert any("Gabriel García Márquez" in autor for autor in autores_texto), "El autor 'Gabriel García Márquez' no aparece en los resultados"

    def test_busqueda_categoria_existente(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/busqueda_inicial_categoria.png')
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys("Novela")
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "libro-card"))
        )
        
        driver.save_screenshot('screenshots/busqueda_categoria_existente.png')
        
        libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
        assert len(libro_cards) > 0, "No se encontraron libros para la búsqueda 'Novela'"
        
        libro_categorias = driver.find_elements(By.CLASS_NAME, "libro-categoria")
        categorias_texto = [categoria.text for categoria in libro_categorias]
        
        assert any("Novela" in categoria for categoria in categorias_texto), "La categoría 'Novela' no aparece en los resultados"

    def test_busqueda_sin_resultados(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/busqueda_inicial_sin_resultados.png')
        
        termino_inexistente = f"LibroInexistente{generate_random_string(10)}"
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys(termino_inexistente)
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "noResultsMessage"))
        )
        
        driver.save_screenshot('screenshots/busqueda_sin_resultados.png')
        
        no_results_message = driver.find_element(By.ID, "noResultsMessage")
        assert "No se encontraron resultados" in no_results_message.text, f"El mensaje de no resultados no es el esperado: {no_results_message.text}"
        
        libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
        assert len(libro_cards) == 0, f"Se encontraron {len(libro_cards)} libros para un término inexistente"

    def test_busqueda_caracteres_especiales(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/busqueda_inicial_caracteres_especiales.png')
        
        caracteres_especiales = "!@#$%^&*()_+-=[]{}|;':,./<>?"
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys(caracteres_especiales)
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        time.sleep(2)
        
        driver.save_screenshot('screenshots/busqueda_caracteres_especiales.png')
        
        assert check_element_exists(driver, By.ID, "searchInput"), "La barra de búsqueda no está visible después de buscar con caracteres especiales"
        
        try:
            no_results_message = driver.find_element(By.ID, "noResultsMessage")
            assert "No se encontraron resultados" in no_results_message.text, "El mensaje de no resultados no es el esperado"
        except NoSuchElementException:
            libro_cards = driver.find_elements(By.CLASS_NAME, "libro-card")
            assert len(libro_cards) > 0, "No se encontraron resultados ni se muestra el mensaje de no resultados"

    def test_busqueda_paginacion(self, driver, screenshot_on_failure):
        driver.save_screenshot('screenshots/busqueda_inicial_paginacion.png')
        
        search_input = driver.find_element(By.ID, "searchInput")
        search_input.clear()
        search_input.send_keys("a")  
        
        search_button = driver.find_element(By.ID, "searchButton")
        search_button.click()
        
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CLASS_NAME, "libro-card"))
        )
        
        driver.save_screenshot('screenshots/busqueda_paginacion_pagina1.png')
        
        pagination_elements = driver.find_elements(By.CLASS_NAME, "pagination")
        
        if pagination_elements and len(pagination_elements) > 0:
            pagination = pagination_elements[0]
            next_page_links = pagination.find_elements(By.XPATH, ".//a[contains(text(), '2') or contains(text(), 'Siguiente')]")
            
            if next_page_links and len(next_page_links) > 0:
                libro_titulos_pagina1 = [titulo.text for titulo in driver.find_elements(By.CLASS_NAME, "libro-titulo")]
                
                next_page_link = next_page_links[0]
                scroll_to_element(driver, next_page_link)
                next_page_link.click()
                
                time.sleep(2)
                
                driver.save_screenshot('screenshots/busqueda_paginacion_pagina2.png')
                
                libro_titulos_pagina2 = [titulo.text for titulo in driver.find_elements(By.CLASS_NAME, "libro-titulo")]
                
                assert libro_titulos_pagina1 != libro_titulos_pagina2, "Los resultados de la segunda página son iguales a los de la primera"
            else:
                pytest.skip("No hay suficientes resultados para probar la paginación (no hay enlace a la página 2)")
        else:
            pytest.skip("No hay suficientes resultados para probar la paginación (no hay elemento de paginación)")