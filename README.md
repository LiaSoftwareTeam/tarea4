# Pruebas Automatizadas con Selenium

Este directorio contiene pruebas automatizadas para el proyecto de Librería utilizando Selenium WebDriver.

## Estructura de las pruebas

- `test_login.py`: Pruebas para el inicio de sesión
- `test_libros.py`: Pruebas CRUD para la gestión de libros
- `test_autores.py`: Pruebas para la visualización y búsqueda de autores
- `test_contacto.py`: Pruebas para el formulario de contacto
- `test_busqueda.py`: Pruebas para la funcionalidad de búsqueda
- `utils/`: Utilidades y funciones de ayuda para las pruebas
- `reports/`: Directorio donde se guardarán los reportes HTML
- `screenshots/`: Directorio donde se guardarán las capturas de pantalla

## Historias de usuario cubiertas

1. **Inicio de sesión**: Como usuario, quiero poder iniciar sesión en el sistema para acceder a funcionalidades exclusivas.
2. **Gestión de libros**: Como administrador, quiero poder crear, ver, actualizar y eliminar libros del catálogo.
3. **Visualización de autores**: Como usuario, quiero poder ver la lista de autores y sus detalles.
4. **Contacto**: Como usuario, quiero poder enviar mensajes de contacto a través del formulario.
5. **Búsqueda**: Como usuario, quiero poder buscar libros y autores por diferentes criterios.

## Ejecución de las pruebas

Para ejecutar todas las pruebas:

```bash
python -m pytest
```

Para ejecutar una prueba específica:

```bash
python -m pytest tests/test_login.py
```

Para generar un reporte HTML:

```bash
python -m pytest --html=reports/report.html
```
