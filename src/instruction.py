import flet as ft

def instruction_run(page, menu_return, phase):
    page.appbar = None
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    
    def get_header(phase):
        match phase:
            case 1:
                return "O nas"
            case 2:
                return "Jak to działa?"
            case 3:
                return "Wyszukiwanie atrakcji"
            case 4:
                return "Generowanie rekomendacji"
            case _:
                raise ValueError("Unsupported phase")
            
    def get_desc(phase):
        match phase:
            case 1:
                return "muSIum to aplikacja, która pozwala użytkownikom na interaktywne odkrywanie atrakcji turystycznych w danym regionie. Użytkownicy mogą wyszukiwać atrakcje, wybierać je z listy i generować spersonalizowane rekomendacje na podstawie swoich preferencji. Aplikacja wykorzystuje nowoczesne technologie do analizy danych i dostarczania wartościowych informacji turystycznych. \n \n"
            case 2:
                return "tekst2"
            case 3:
                return "tekst3"
            case 4:
                return "tekst4"
            case _:
                raise ValueError("Unsupported phase")
            
    def get_button_text(phase):
        match phase:
            case 1 | 2 | 3:
                return "Dalej"
            case 4:
                return "Zakończ"
            case _:
                raise ValueError("Unsupported phase")
            
    def get_footer(phase):
        match phase:
            case 1 | 2 | 3:
                return "Kliknij Dalej, aby przejść do kolejnego etapu\n"
            case 4:
                return "Kliknij Zakończ aby rozpocząć korzystanie z aplikacji\n"
            case _:
                raise ValueError("Unsupported phase")
            
    def bordered_text(value, size, color):
        return ft.Container(
            content=ft.Text(
                value=value,
                size=size,
                color=color,
                text_align=ft.TextAlign.CENTER,
            ),
            border=ft.Border.all(1, ft.Colors.GREY_700),
            border_radius=ft.BorderRadius.all(8),
            padding=10,
            width=350,
        )

    def next_phase():
        nonlocal phase
        phase += 1
        if (phase > 4):
            menu_return()
        else:
            page.clean()
            instruction_run(page, menu_return, phase)
            
    header = get_header(phase)
    desc = get_desc(phase)
    footer = get_footer(phase)
    button_text = get_button_text(phase)
    
    layout = ft.Column(
        controls=[
            ft.Image(src="logo.png", width=100, height=100),
            ft.Text(value="muSIum", size=30, color=ft.Colors.GREEN_ACCENT_700),
            bordered_text(header, 20, ft.Colors.BLACK),
            bordered_text(desc, 12, ft.Colors.BLACK),
            bordered_text(footer, 12, ft.Colors.BLACK),
            ft.Text(str(phase) + "/" + "4", size=20, color=ft.Colors.BLACK),
            ft.FilledButton(button_text, on_click=lambda e: next_phase(), width=200, height=50)
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
    
    page.add(layout)