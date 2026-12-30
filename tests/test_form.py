from types import SimpleNamespace
from unittest.mock import patch

import flet as ft

from form import AttractionField, Application, FormField


def test_attraction_field_formats_text_and_frames_image():
    field = AttractionField(
        name="Museum",
        description="a historic building",
        image_url="museum.png",
    )

    title, details = field.content.controls
    description, image_frame = details.controls

    assert field.description == "A historic building"
    assert title.text_align == ft.TextAlign.CENTER
    assert description.value == "A historic building"
    assert description.text_align == ft.TextAlign.CENTER
    assert isinstance(image_frame, ft.Container)
    assert image_frame.border == ft.Border.all(1, ft.Colors.BLACK)
    assert image_frame.border_radius == ft.BorderRadius.all(0)


def test_multichoice_submission_stores_selected_options_by_label():
    app = Application(phase=3, client=None)
    field = FormField(
        field_type="multichoice",
        label="preferences",
        question="What do you like?",
        options=["outdoors", "museums", "history"],
    )
    field.input_field.controls[0].value = True
    field.input_field.controls[2].value = True
    app.fields = [field]

    with patch.object(app, "update"):
        app.submit_form(None)

    assert app.formValues == {"preferences": ["outdoors", "history"]}


def test_search_attractions_renders_matching_results_without_resetting_query():
    app = Application(phase=1, client=None, loading=None, loading_text=None)
    app.formValues["preselect"] = "Tak"
    app.phase = 2
    app.city_attractions = [
        {
            "id": 0,
            "name": "Muzeum Narodowe",
            "description": "A museum",
            "image_url": "museum.png",
        },
        {
            "id": 1,
            "name": "Zamek Królewski",
            "description": "A castle",
            "image_url": "castle.png",
        },
    ]
    app.fields = app.get_fields()
    app.content = app.build_content()
    search_field = app.fields[0]
    search_row = app.content.controls[1]
    search_field.input_field.value = " muzeum "

    with patch.object(app.content, "update"):
        app.search_attractions(SimpleNamespace(control=search_field.input_field))

    assert search_field.input_field.value == " muzeum "
    assert app.content.controls[1] is search_row
    assert app.fields == [search_field, app.city_attractions_dict[0]]
    assert app.content.controls[2].controls[0] is app.city_attractions_dict[0]

    search_field.input_field.value = ""
    with patch.object(app.content, "update"):
        app.search_attractions(SimpleNamespace(control=search_field.input_field))

    assert app.fields == [search_field]
    assert len(app.content.controls) == 3


def test_phase_two_renders_search_box_and_city_attractions():
    app = Application(phase=1, client=None, loading=None, loading_text=None)
    app.formValues["preselect"] = "Tak"
    app.phase = 2
    app.city_attractions = [
        {
            "id": 0,
            "name": "Muzeum Narodowe",
            "description": "A museum",
            "image_url": "museum.png",
        }
    ]

    app.fields = app.get_fields()
    app.content = app.build_content()

    assert app.fields[0].name == "searched_attraction"
    assert app.fields[1].name == "Muzeum Narodowe"
    assert app.content.controls[1].controls[0] is app.fields[0]
    assert app.content.controls[2].controls[0] is app.fields[1]


def test_submit_with_selected_search_result_advances_to_next_phase():
    app = Application(phase=2, client=None)
    app.formValues["preselect"] = "Tak"
    search_field = FormField(
        field_type="text",
        label="searched_attraction",
    )
    search_field.input_field.value = "Muzeum"
    attraction = app.example_attraction_list[0]
    app.selected_attractions = [attraction]
    app.fields = [search_field, attraction]

    with patch.object(app, "update"):
        app.submit_form(None)

    assert app.phase == 3
    assert [field.name for field in app.fields] == [
        "walking",
        "preferences",
        "intensity",
        "days",
    ]


def test_submit_form_updates_field_when_clearing_validation_message():
    app = Application(phase=1)
    city_field, preselect_field = app.formFields
    city_field.content.controls.append(
        ft.Text(value="To pole jest wymagane", color=ft.Colors.RED, size=12)
    )
    city_field.input_field.value = "Warsaw"

    with (
        patch.object(city_field, "update") as city_update,
        patch.object(preselect_field, "update"),
        patch.object(app, "update"),
    ):
        app.submit_form(None)

    assert all(
        not isinstance(control, ft.Text)
        or control.value != "To pole jest wymagane"
        for control in city_field.content.controls
    )
    city_update.assert_called_once_with()
    assert app.phase == 1


def test_submit_form_rebuilds_controls_for_next_phase():
    app = Application(phase=1)
    app.formFields[0].input_field.value = "Warsaw"

    with patch.object(app, "update") as update:
        app.submit_form(None)

    assert app.phase == 2
    assert app.formValues["city"] == "Warsaw"
    assert [row.controls[0].name for row in app.content.controls[:-1]] == [
        "name",
        "age",
    ]
    update.assert_called_once_with()


def test_submit_form_rejects_non_numeric_number_field_value():
    app = Application(phase=1, client=None)
    number_field = FormField(field_type="number", label="days")
    number_field.input_field.value = "several"
    app.fields = [number_field]

    with patch.object(number_field, "update"):
        app.submit_form(None)

    assert app.phase == 1
    assert number_field.content.controls[-1].value == "Wprowadź poprawną liczbę"


def test_submit_form_accepts_numeric_number_field_value():
    app = Application(phase=1, client=None)
    number_field = FormField(field_type="number", label="days")
    number_field.input_field.value = "3"
    app.fields = [number_field]

    with patch.object(app, "update"):
        app.submit_form(None)

    assert app.formValues["days"] == "3"
    assert app.phase == 2
