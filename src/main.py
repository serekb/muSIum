import flet as ft
import flet_lottie as ftl
import form
def main(page: ft.Page):
    page.title = "Krzyżówki na dziś"
    page.adaptive = True
    
    #Background color - white
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#ffffff"


    #window size
    page.window.width = 450
    page.window.height = 750
    page.window.min_width = 450
    page.window.min_height = 750
    page.window.resizable = True
    page.window.center()

    #loading overlay
    loading = ft.Container(
        visible = False,
        expand = True,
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
                ft.Text("Trwa generowanie planu...", color = ft.Colors.BLACK, size = 16),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            tight=True
        )
    )
    page.overlay.append(loading)
    
    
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
