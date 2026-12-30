import flet as ft
import flet_lottie as ftl
from pathlib import Path
import AI
import instruction
import form


def main(page: ft.Page):
    page.title = "muSIum"
    
    #window icon
    icon_path = Path(__file__).parent / "assets" / "logo.ico"
    page.window.icon = str(icon_path)
    page.adaptive = True

    #Background color - white
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#ffffff"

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
    #window size
    page.window.width = 450
    page.window.height = 750
    page.window.min_width = 450
    page.window.min_height = 750
    page.window.resizable = True
    page.run_task(page.window.center)

    #loading overlay
    loading_text = ft.Text("Trwa pobieranie zabytków z bazy...", color=ft.Colors.BLACK, size=16)

    loading = ft.Container(
        visible = False,
        expand = True,
        left=0,
        top=0,
        right=0,
        bottom=0,
        bgcolor="#ffffff",
        alignment = ft.Alignment.CENTER,
        content = ft.Column(
            [
                ftl.Lottie(
                    src = "loading.json",
                    repeat = True,
                    reverse = False,
                    animate = True,
                    width = 200,
                    height =200,
                    scale = 2.0
                ),
                loading_text,
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            tight=True
        )
    )
    page.overlay.append(loading)
    
    def run(phase, client = client):
        page.clean()
        form.form_run(page, menu_return=menu, phase = phase, client = client, loading = loading, loading_text=loading_text)
        
    def more_info(phase):
        page.clean()
        instruction.instruction_run(page, menu_return=menu, phase = phase)
    
    def menu():
        page.clean()
        page.appbar = None
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        #adding app logo
        logo = ft.Image(
            src = "logo.png",
            width = 250,
            height = 250,
        )

        layout = ft.Column(
            controls=[
                ft.FilledButton("Zaczynamy", on_click=lambda e: run(phase = 1), width=200, height=50),
                ft.Text(value = "Dowiedz się jak to działa", size=12, text_align = ft.TextAlign.CENTER, color=ft.Colors.BLACK, on_tap=lambda e: more_info(phase = 1), selectable=True)
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
        #page.add(buttons)
        page.add(
            ft.Column(
                controls=[logo, layout],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
                spacing = 20
            )
        )

    menu()


if __name__ == "__main__":
    ft.run(main)
