import flet as ft
import form
def main(page: ft.Page):
    page.title = "Krzyżówki na dziś"
    page.adaptive = True
    
    def run(phase):
        page.clean()
        form.form_run(page, menu_return=menu, phase = phase)
    
    def menu():
        page.clean()
        page.appbar = None
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        buttons = ft.Row(
            controls=[
                ft.FilledButton("Zaczynamy", on_click=lambda e: run(phase = 1), width=200, height=50)
            ],
            alignment=ft.MainAxisAlignment.CENTER
        )
        page.add(buttons)

    menu()


if __name__ == "__main__":
    ft.run(main)
