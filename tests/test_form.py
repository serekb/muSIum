from unittest.mock import patch

import flet as ft

from form import Application, FormField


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
