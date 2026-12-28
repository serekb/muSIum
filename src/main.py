import flet as ft
import AI
import instruction
import form

def main(page: ft.Page):
    page.title = "Krzyżówki na dziś"
    page.adaptive = True
    page.theme = ft.Theme(
        color_scheme_seed=ft.Colors.INDIGO,
        color_scheme=ft.ColorScheme(
            primary="#114919",         # exact brand primary
            secondary=ft.Colors.AMBER, # accent not derived from the seed
            surface="#7D8A7F",         # off-white page background
        ),
    )
    
    client = AI.environment_preparation()
    
    def run(phase, client = client):
        page.clean()
        form.form_run(page, menu_return=menu, phase = phase, client = client)
        
    def more_info(phase):
        page.clean()
        instruction.instruction_run(page, menu_return=menu, phase = phase)
    
    def menu():
        page.clean()
        page.appbar = None
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        layout = ft.Column(
            controls=[
                ft.FilledButton("Zaczynamy", on_click=lambda e: run(phase = 1), width=200, height=50),
                ft.Text(value = "Dowiedz się jak to działa", size=12, color=ft.Colors.BLACK, on_tap=lambda e: more_info(phase = 1), selectable=True)
            ],
            alignment=ft.MainAxisAlignment.CENTER
        )
        page.add(layout)

    menu()


if __name__ == "__main__":
    ft.run(main)
