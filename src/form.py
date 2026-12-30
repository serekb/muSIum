import flet as ft
import AI
import asyncio
import map

HOW_MANY_ATTRACTIONS_LIST = 100
HOW_MANY_ATTRACTIONS_IN_FORM = 30

class AttractionField(ft.Container):
    def __init__(self, name, description, image_url, on_click=None):
        super().__init__()
        self.border = ft.Border.all(10, ft.Colors.GREY_300)
        self.border_radius = ft.BorderRadius.all(30)
        self.expand = True
        self.max_width = 400
                
        self.name = name
        self.description = description[:1].upper() + description[1:] if description else ""
        self.image_url = image_url

        self.on_click = on_click
        
        self.obligatory=False
        self.selected = False

        self.content = ft.Column(
            controls=[
                ft.Text(
                    value=name,
                    color=ft.Colors.BLACK,
                    size=20,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Row(
                    controls=[
                        ft.Text(
                            value=self.description,
                            color=ft.Colors.BLACK,
                            size=16,
                            expand=True,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Container(
                            content=ft.Image(
                                src=image_url,
                                width=100,
                                height=100,
                            ),
                            border=ft.Border.all(1, ft.Colors.BLACK), # to nie wygląda dobrze ale nie wiem co tu zrobić
                            border_radius=ft.BorderRadius.all(0),
                            padding=0,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )

    def get_value(self):
        return self.name


class FormField(ft.Container):
    def __init__(self,  field_type="text", label = None, question = None,  options = None, on_change = None, obligatory = False):
        super().__init__()
        self.border = ft.Border.all(3, ft.Colors.GREY_700)
        self.border_radius = ft.BorderRadius.all(10)
        self.padding = 10
        self.max_width = 400
        
        self.name = label
        self.field_type = field_type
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
    def __init__(self, phase, client, loading, loading_text):
        super().__init__()
        self.phase= phase
        self.client = client
        self.expand = True
        self.formValues = {}
        self.fields = []
        #self.NUMFIELDS = 1
        self.city_attractions = []
        self.city_attractions_dict = {}
        self.searched_attractions = []
        self.selected_attractions = []
        self.loading = loading
        self.loading_text = loading_text
        
        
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

    def show_loading(self, message):
        
        if self.loading is not None:
            self.loading_text.value = message
            self.loading.visible = True
            if self.page is not None:
                self.page.update()

    def hide_loading(self):
        if self.loading is not None:
            self.loading.visible = False
            if self.page is not None:
                self.page.update()

    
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
            if not isinstance(field, FormField):
                continue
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
                return
            
            if field.name == "searched_attraction" and not self.selected_attractions:
                print("No attractions selected. Please select at least one attraction.")
                field.content.controls.append(ft.Text(value="Wybierz przynajmniej jedną atrakcję", color=ft.Colors.RED, size=12))
                field.update()
                return
            
            # if field.name == "preselect" and value == "Poleć mi":
            #     self.phase += 1
            
            self.formValues[field.name] = value

        if self.phase == 2 and not self.selected_attractions:
            print("Wybierz przynajmniej jedną atrakcję") # to mozna jakos wyswietlic, ale nwm
            #return

        if self.phase == 1:
            self.selected_attractions = []

        self.phase += 1

        if self.phase == 2:
            if self.page is not None:
                self.page.run_task(self.get_attractions)
                return

        if self.phase > 4:
            #print("Form submission complete. Final values:")
            #print(self.formValues)
            #print(list(attraction.name for attraction in self.selected_attractions))
            if self.page is not None:
                self.page.run_task(self.run_prompt)
            #self.run_prompt()
            return
        self.fields = self.get_fields()
        self.content = self.build_content()
        self.update()

    async def get_attractions(self):
        self.show_loading("Trwa pobieranie zabytków z bazy...")
        try:
            self.city_attractions = await asyncio.to_thread(
            map.get_city_attractions,
            self.formValues["city"], 
            limit=HOW_MANY_ATTRACTIONS_LIST)

            if self.formValues["preselect"] != "Tak":
                self.phase = 3  # pomijamy listę

            for idx,attraction in enumerate(self.city_attractions):
                attraction["id"] = idx
            #self.city_attractions_dict = {attr["name"]: {"ID": i} for i, attr in enumerate(self.city_attractions, start=1)}
        except Exception as e:
            self.content = ft.Column(
                    controls=[
                        self.get_header(),
                        ft.Text(value=f"Wystąpił błąd {e}", color=ft.Colors.RED, size=20)
                        ]
                    )
            self.update()
        finally:
            self.hide_loading()
            self.fields = self.get_fields()
            self.content = self.build_content()
            self.update()
        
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
                self.city_attractions_dict = {
                    attr["id"]: AttractionField(
                        name=attr["name"],
                        description=attr["description"],
                        image_url=attr["image_url"],
                        on_click=lambda e: self.select_attraction(e),
                    )
                    for attr in self.city_attractions
                }
                return [
                    FormField(question="Wpisz nazwę atrakcji",
                              field_type="text",
                              label="searched_attraction",
                              on_change=lambda e: self.search_attractions(e))
                ] + [
                    self.city_attractions_dict[attr["id"]]
                    for attr in self.city_attractions[:HOW_MANY_ATTRACTIONS_IN_FORM]
                ]
            case 3:
                return [
                    FormField(question="Poruszam się głównie pieszo",
                              field_type="checkbox",
                              label="walking"),
                    
                    FormField(question="Jakie masz preferencje co do zwiedzania",
                              field_type="multichoice",
                              options = ["tereny zielone", "muzea", "historia", "sekrety lokalnych mieszkańców", "inne/brak"],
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
            self.city_attractions_dict[attraction["id"]]
            for attraction in self.city_attractions
            if query and query in attraction["name"].casefold()
        ]
        if e.control.value == "":
            self.searched_attractions = [
                self.city_attractions_dict[attraction["id"]]
                for attraction in self.city_attractions[:HOW_MANY_ATTRACTIONS_IN_FORM]
            ]
        
        self.fields = [search_field] + self.searched_attractions
        self.content.controls[2:-1] = [
            self.build_field_row(attraction)
            for attraction in self.searched_attractions
        ]
        self.content.update()
        
    def select_attraction(self, e):
        e.control.selected = not e.control.selected
        if e.control.selected:
            self.selected_attractions.append(e.control)
            e.control.border = ft.Border.all(10, ft.Colors.GREEN_600)
        else:
            self.selected_attractions.remove(e.control)
            e.control.border = ft.Border.all(10, ft.Colors.GREY_300)
        e.control.update()

    async def run_prompt(self):
        self.show_loading("Trwa generowanie planu...")
        try: 
            selected_names = [a.name for a in self.selected_attractions]

            #intensity values
            if self.formValues["intensity"] == "intensywnie":
                intensity = "Co najmniej 10 zabytków dziennie"
                number = 10
            elif self.formValues["intensity"] == "umiarkowanie":
                intensity = "Około 7 zabytków dziennie"
                number = 7
            else: 
                intensity = "Nie więcej niż 5 zabytków dziennie"
                number = 5

            number_of_attractions = min(number * int(self.formValues["days"]), len(self.city_attractions)) - len(selected_names)
            city_attractions = [(a['name'], a['id']) for a in self.city_attractions][:number_of_attractions]

            response = await asyncio.to_thread(
                AI.generate_trip_plan,
                self.client,
                self.formValues["city"],
                self.formValues["preselect"] == "Poleć mi",
                selected_names,
                city_attractions,
                self.formValues["days"],
                self.formValues["walking"],
                self.formValues["preferences"],
                intensity,
                self.formValues["extra"],
            )

            self.content = ft.Column(
                        controls=[
                            self.get_header(),
                            ft.Text(value=response, color=ft.Colors.BLACK, size=20)
                        ]
                    )
            self.update()
        except Exception as e:
            self.content = ft.Column(
                        controls=[
                            self.get_header(),
                            ft.Text(value=f"Wystąpił błąd {e}", color=ft.Colors.RED, size=20)
                            ]
                        )
            self.update()
        finally:
            self.hide_loading()
            '''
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
            )'''
            self.update()

def form_run(page, phase, client, menu_return = None, loading = None, loading_text = "Trwa poberanie zabytków z bazy..."):
    app = Application(phase = phase, client = client, loading = loading, loading_text=loading_text)
    app.expand = True
    page.appbar = ft.AppBar(
        leading=ft.Container(
            content=ft.FilledButton("ZACZNIJ OD POCZĄTKU", on_click=lambda e: menu_return(), width=250, height=50),
            padding=10  
        ),
        leading_width=250,
        bgcolor=ft.Colors.TRANSPARENT 
    )
    
    page.add(app)