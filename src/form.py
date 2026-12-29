import flet as ft
import AI
import map

class AttractionField(ft.Container):
    def __init__(self, name, description, image_url, on_click=None):
        super().__init__()
        self.name = name
        self.description = description
        self.image_url = image_url
        self.border = ft.Border.all(10, ft.Colors.GREY_300)
        self.border_radius = ft.BorderRadius.all(30)
        self.selected = False
        self.on_click = on_click
        self.obligatory=False

        self.content = ft.Column(
            controls=[
                ft.Text(value=name, color=ft.Colors.BLACK, size=20),
                ft.Row(
                    controls=[
                        ft.Text(value=description, color=ft.Colors.BLACK, size=16),
                        ft.Image(src=image_url, width=100, height=100)
                    ]
                )
            ]
        )
        
    def get_value(self):
        return self.name
                
        
class FormField(ft.Container):
    def __init__(self,  field_type="text", label = None, question = None,  options = None, on_change = None, obligatory = False):
        super().__init__()
        self.name = label
        self.field_type = field_type
        self.border = ft.Border.all(3, ft.Colors.GREY_700)
        self.border_radius = ft.BorderRadius.all(10)
        self.padding = 10
        self.obligatory = obligatory
        
        if field_type == "text":
            self.input_field = ft.TextField(on_change=on_change)
        elif field_type == "number":
            self.input_field = ft.TextField(key=label, keyboard_type=ft.KeyboardType.NUMBER,input_filter=ft.NumbersOnlyInputFilter())
        elif field_type == "checkbox":
            self.input_field = ft.Checkbox()
        elif field_type == "radio":
            self.input_field = ft.RadioGroup(
                content=ft.Column(
                    controls=[ft.Radio(value=option, label=option) for option in options],
                    scroll=ft.ScrollMode.AUTO
                )
            )
        elif field_type == "multichoice":
            self.input_field = ft.Column(
                controls=[
                    ft.Checkbox(label=option, value=False)
                    for option in options
                ],
                spacing=0,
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
        if self.field_type == "multichoice":
            return [
                checkbox.label
                for checkbox in self.input_field.controls
                if checkbox.value
            ]
        return self.input_field.value

class Application(ft.Container):
    def __init__(self, phase, client):
        super().__init__()
        self.phase= phase
        self.client = client
        self.expand = True
        self.formValues = {}
        self.fields = []
        #self.NUMFIELDS = 1
        self.searched_attractions = []
        self.selected_attractions = []
        
        self.example_attraction_list = [
                        #lista strakcji które poleca LLM?
                        AttractionField(name="Muzeum Narodowe",
                                        description="cos wiecej",
                                        image_url = "https://flet.dev/img/logo.svg",
                                        on_click=lambda e: self.select_attraction(e)),
                        
                        AttractionField(name="Zamek Królewski",
                                        description="cos wiecej",
                                        image_url = "https://flet.dev/img/logo.svg",
                                        on_click=lambda e: self.select_attraction(e))
                    ]    
        
        self.fields = self.get_fields()

        self.content = self.build_content()
    
    def build_content(self):
        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=
                [self.get_header()]
                + 
                [self.build_field_row(field) for field in self.fields]
                + 
                [
                ft.FilledButton(
                    "Zatwierdź",
                    on_click=lambda e: self.submit_form(e),
                    width=200,
                    height=50,
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )

    def build_field_row(self, field):
        return ft.Row(
            controls=[field],
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        )
        
    def submit_form(self, e):
        for field in self.fields:
            value = field.get_value()
            potential_error = field.content.controls[-1]
            
            #sprawdzanie czy już wyświetlił się komunikat o brakującym p[olu]
            if potential_error is not None and isinstance(potential_error, ft.Text) and (potential_error.value == "To pole jest wymagane" or potential_error.value == "Wybierz przynajmniej jedną atrakcję"):
                field.content.controls.pop()
                field.update()
                
            #sprawdzanie czy pole jest puste i wyświetlanie komunikatu o błędzie
            if field.obligatory and (value is None or value == "" or value == []):
                field.content.controls.append(ft.Text(value="To pole jest wymagane", color=ft.Colors.RED, size=12))
                field.update()
                print(f"Field '{field.name}' is empty. Please fill it out.")
                return
            
            if field.name == "searched_attraction" and not self.selected_attractions:
                print("No attractions selected. Please select at least one attraction.")
                field.content.controls.append(ft.Text(value="Wybierz przynajmniej jedną atrakcję", color=ft.Colors.RED, size=12))
                field.update()
                return
            
            # if field.name == "preselect" and value == "Poleć mi":
            #     self.phase += 1
            
            self.formValues[field.name] = value
            
        self.phase += 1
        if self.phase > 4:
            print("Form submission complete. Final values:")
            print(self.formValues)
            print(list(attraction.name for attraction in self.selected_attractions))
            self.run_prompt()
            return
        self.fields = self.get_fields()
        self.content = self.build_content()
        self.update()
        print(self.formValues)
        print(list(attraction.name for attraction in self.selected_attractions))
    
    def get_fields(self):
        match self.phase:
            case 1:
                return [
                    FormField(question="Wybierz miasto",
                              field_type="text",
                              label="city",
                              obligatory=True), #ft.SubmenuButton
                    #do sprawdzenie selection jako placeholder 
                    #czy potencjalnie chcemy żeby to był jakiś dropdown nie wiem jak to zrobić
                    FormField(question="Masz już coś na oku?",
                              field_type="radio",
                              options=["Tak", "Poleć mi"],
                              label="preselect",
                              obligatory=True),
                ]
            case 2:
                if self.formValues.get("preselect") == "Tak":
                    return [
                        FormField(question="Wpisz nazwę atrakcji",
                                  field_type="text",
                                  label="searched_attraction",
                                  on_change = lambda e: self.search_attractions(e))
                        ] + [
                            attraction for attraction in self.searched_attractions
                    ]
                else:
                    return self.example_attraction_list
            case 3:
                return [
                    FormField(question="Poruszam się głównie pieszo",
                              field_type="checkbox",
                              label="walking"),
                    
                    FormField(question="Jakie masz preferencje co do zwiedzania",
                              field_type="multichoice",
                              options = ["na świeżym powietrzu", "muzea", "ciekawostki", "inne/brak"],
                              label="preferences",
                              obligatory=True),
                    
                    FormField(question="Jak intensywnie chcesz zwiedzać",
                              field_type="radio",
                              options = ["intensywnie", "umiarkowanie", "spokojnie"],
                              label="intensity",
                              obligatory=True),
                    
                    FormField(question="Ile dni chcesz spędzić na zwiedzaniu",
                              field_type="number",
                              label="days",
                              obligatory=True)
                ]
            case 4:
                return [
                    FormField(question="Wpisz wszystkie dodatkowe uwagi,\n które zostaną przekazane Sztucznej Inteligencji",
                              field_type="text",
                              label="extra")
                ]
            case _:
                raise ValueError("Unsupported phase")
            
            
    def get_header(self):
        match self.phase:
            case 1:
                header = "Co dzisiaj zwiedzamy"
            case 2:
                if self.formValues.get("preselect") == "Tak":
                    header = "Jakie masz preferencje co do zwiedzania"
                else:
                    header = "Oto kilka naszych propozycji, które mogą Cię zainteresować"
            case 3:
                header = "Powiedz nam coś więcej o sobie"
            case 4:
                header = "Dodatkowe uwagi"
            case 5:
                header = "Twój wygenerowany plan podróży"
            case _:
                raise ValueError("Unsupported phase")

        return (ft.Text(value=header, color=ft.Colors.BLACK, size=30))
    
    def search_attractions(self, e):
        query = (e.control.value or "").strip().casefold()
        search_field = next(
            field for field in self.fields if field.name == "searched_attraction"
        )
        self.searched_attractions = [
            attraction
            for attraction in self.example_attraction_list
            if query and query in attraction.name.casefold()
        ]
        self.fields = [search_field] + self.searched_attractions
        self.content.controls[2:-1] = [
            self.build_field_row(attraction)
            for attraction in self.searched_attractions
        ]
        self.content.update()
        print(self.selected_attractions)
        
    def select_attraction(self, e):
        e.control.selected = not e.control.selected
        if e.control.selected:
            self.selected_attractions.append(e.control)
            e.control.border = ft.Border.all(10, ft.Colors.GREEN_600)
        else:
            self.selected_attractions.remove(e.control)
            e.control.border = ft.Border.all(10, ft.Colors.GREY_300)
        e.control.update()
    '''
    def run_prompt(self):
        self.content = ft.Column(
            controls=[
                self.get_header(),
                ft.ProgressRing( width=40, height=40,stroke_width=4)
            ]
        )
        print(self.formValues["city"] + '\n')
        response = AI.generate_trip_plan(self.client, self.formValues['city'], self.formValues["preselect"] == "Poleć mi", self.selected_attractions,
                                         3, self.formValues["walking"], self.formValues["preferences"],
                                         'intensywnie', self.formValues["extra"])
        #trzeba jeszcze dni i intensywność
        self.content = ft.Column(
            controls=[
                self.get_header(),
                ft.Text(value=response, color=ft.Colors.BLACK, size=20)
            ]
        )
        self.update()
    '''
    def run_prompt(self):
            
            self.content = ft.Column(
                controls=[
                    self.get_header(),
                    ft.ProgressRing(width=40, height=40, stroke_width=4),
                    ft.Text("Generuję plan i obliczam trasy piesze...", size=16),
                ]
            )
            self.update()


            selected_names = [a.name for a in self.selected_attractions]
            response = AI.generate_trip_plan(
                self.client,
                self.formValues["city"],
                self.formValues["preselect"] == "Poleć mi",
                selected_names,
                self.formValues["days"],
                self.formValues["walking"],
                self.formValues["preferences"],
                self.formValues["intensity"],
                self.formValues["extra"],
            )

            # tu buduje sie zakładki dla każdego dnia
            day_tabs = []
            day_views = []
            for day in response["trip_plan"]:
                day_num = day["trip_day"]
                attractions = day["attractions"]
                coords = [(a["lat"], a["lon"]) for a in attractions]

                # TRASA TUTEJ
                route_info = map.get_walking_route(coords)

                # Lista kart atrakcji z dystansem między nimi
                day_items = [
                    ft.Text(
                        f"Łącznie pieszo: {route_info['total_distance_km']} km (~{route_info['total_duration_min']} min)",
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.BLUE_700,
                    )
                ]

                for i, attr in enumerate(attractions):
                    day_items.append(
                        ft.Container(
                            content=ft.Column([
                                ft.Text(f"{i+1}. {attr['attraction_name']}", weight=ft.FontWeight.BOLD, size=16),
                                ft.Text(attr["attraction_description"], size=13),
                            ]),
                            padding=10,
                            border=ft.Border.all(1, ft.Colors.GREY_300),
                            border_radius=10,
                        )
                    )
                    # odległość piesza miedzy punktami
                    if i < len(route_info["legs"]):
                        leg = route_info["legs"][i]
                        day_items.append(
                            ft.Text(
                                f"   ↓ {leg['distance_m']} m (~{leg['duration_min']} min pieszo)",
                                color=ft.Colors.GREY_700,
                                size=12,
                            )
                        )

                # Układ, lewo atrakcje, prawo mapka
                day_view = ft.Row(
                    controls=[
                        ft.Column(controls=day_items, scroll=ft.ScrollMode.AUTO, width=380),
                        ft.Container(
                            content=map.build_day_map(attractions, route_info),
                            expand=True,
                            height=500,
                            border_radius=12,
                        ),
                    ],
                    expand=True,
                )

                day_tabs.append(ft.Tab(label=f"Dzień {day_num}"))
                day_views.append(day_view)

            # Wyświetlanie
            self.content = ft.Column(
                controls=[
                    self.get_header(),
                    ft.Text(response["city_description"], size=14),
                    ft.Text(f"Wskazówki: {response['trip_tips']}", size=13, italic=True),
                    ft.Tabs(
                        selected_index=0,
                        length=len(day_tabs),
                        expand=True,
                        height=550,
                        content=ft.Column(
                            expand=True,
                            controls=[
                                ft.TabBar(tabs=day_tabs),
                                ft.TabBarView(
                                    expand=True,
                                    controls=day_views,
                                ),
                            ],
                        ),
                    )
                ],
                expand=True,
            )
            self.update()

def form_run(page, phase, client, menu_return = None):
    app = Application(phase = phase, client = client)

    page.appbar = ft.AppBar(
        leading=ft.Container(
            content=ft.FilledButton("ZACZNIJ OD POCZĄTKU", on_click=lambda e: menu_return(), width=250, height=50),
            padding=10  
        ),
        leading_width=250,
        bgcolor=ft.Colors.TRANSPARENT 
    )
    
    page.add(app)