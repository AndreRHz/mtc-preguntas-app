"""Ayudas comunes de las pruebas con navegador."""


def abrir_temas(pag):
    """En el inicio, abre todos los temas cerrados para ver sus familias."""
    pag.wait_for_selector('section[data-tema]')
    cerrados = pag.locator('section[data-tema]:not([data-abierto]) h2 button')
    while cerrados.count():
        cerrados.first.click()
    pag.wait_for_selector('[data-familia]')
