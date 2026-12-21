import flet as ft

        
class FormField(ft.Container):
    def __init__(self,  field_type="text", label = None, question = None, options = None):
        super().__init__()
        self.name = label
        self.field_type = field_type
        if field_type == "text":
            self.input_field = ft.TextField()
        elif field_type == "number":
            self.input_field = ft.TextField(key=label, keyboard_type=ft.KeyboardType.NUMBER)
        elif field_type == "checkbox":
            self.input_field = ft.Checkbox()
        elif field_type == "radio":
            self.input_field = ft.RadioGroup(
                content=ft.Row(
                    controls=[ft.Radio(value=option, label=option) for option in options]
                )
            )
        else:
            raise ValueError("Unsupported field type")
        self.content = ft.Column(
            controls=[
                ft.Text(value=question, color=ft.Colors.BLACK, size=20),
                self.input_field
            ]
        )

    def get_value(self):
        return self.input_field.value

class Application(ft.Container):
    def __init__(self, phase):
        super().__init__()
        self.phase= phase
        self.formValues = {}
        self.formFields = []
        #self.NUMFIELDS = 1
        
        self.formFields = self.get_formFields()

        self.content = self.build_content()

    def build_content(self):
        return ft.Column(
            controls=[
                ft.Row(controls=[field]) for field in self.formFields
            ] + [
                ft.FilledButton(
                    "Zatwierdź",
                    on_click=lambda e: self.submit_form(e),
                    width=200,
                    height=50,
                )
            ]
        )
        
    def submit_form(self, e):
        for field in self.formFields:
            value = field.get_value()
            potential_error = field.content.controls[-1]
            if potential_error is not None and isinstance(potential_error, ft.Text) and potential_error.value == "To pole jest wymagane":
                field.content.controls.pop()
                field.update()
            if value is None or value == "":
                field.content.controls.append(ft.Text(value="To pole jest wymagane", color=ft.Colors.RED, size=12))
                field.update()
                print(f"Field '{field.name}' is empty. Please fill it out.")
                return
            self.formValues[field.name] = value
        self.phase += 1
        self.formFields = self.get_formFields()
        self.content = self.build_content()
        self.update()
        print(self.formValues)

        
    def get_formFields(self):
        match self.phase:
            case 1:
                return [
                    FormField(question="Wybierz miasto", field_type="text", label="city"), #do sprawdzenie selection jako placeholder
                    FormField(question="Masz już coś na oku?", field_type="radio", options=["Tak", "Poleć mi"], label="preselect"),
                ]
            case 2:
                return [
                    FormField(question="Poruszam się głównie pieszo", field_type="checkbox", label="walking"),
                    FormField(question="Jakie masz preferencje co do zwiedzania", field_type="radio", options = ["na świeżym powietrzu", "muzea", "ciekawostki", "inne/brak"], label="preferences"),
                ]
            case _:
                raise ValueError("Unsupported phase")

    

def form_run(page, phase, menu_return = None):
    app = Application(phase = phase)
    page.add(ft.Text(value="Co dzisiaj zwiedzamy", color=ft.Colors.BLACK, size=30))
    page.add(app)