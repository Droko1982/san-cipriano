"""
Visitors forms - Main inquiry form
"""

import re

from django import forms
from django.utils.translation import gettext_lazy as _

from apps.content.packages import PACKAGES

from .models import VisitorInquiry
from .questions import is_concrete_question

# Package -> services stored on the inquiry (ServiceChoice)
PACKAGE_SERVICES = {
    "stay": ["hospedaje", "alimentacion"],
    "stay_guide": ["hospedaje", "alimentacion", "guia"],
    "guide": ["guia"],
    "booked": ["otro"],
}


class VisitorInquiryForm(forms.ModelForm):
    """
    Main visitor inquiry form.
    This is the central form that gates access to detailed information.
    """

    package = forms.ChoiceField(
        choices=[(key, value[0]) for key, value in PACKAGES.items()]
        + [("booked", _("Ya tengo una reserva"))],
        label=_("¿Qué paquete quieres?"),
        error_messages={"required": _("Elige un paquete.")},
    )

    # Privacy consent
    privacy_consent = forms.BooleanField(
        required=True,
        label=_("Acepto que mis datos sean utilizados para contactarme"),
        widget=forms.CheckboxInput(
            attrs={"class": "consent-checkbox"}
        )
    )

    class Meta:
        model = VisitorInquiry
        fields = [
            "full_name",
            "phone",
            "email",
            "city",
            "country",
            "estimated_arrival",
            "estimated_departure",
            "number_of_people",
            "number_of_children",
            "special_requests",
        ]
        widgets = {
            "full_name": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("Tu nombre completo"),
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("+57 300 123 4567"),
                    "type": "tel",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("tu@correo.com"),
                }
            ),
            "city": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("Bogotá, Cali, Medellín..."),
                }
            ),
            "country": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": _("Colombia"),
                }
            ),
            "estimated_arrival": forms.DateInput(
                attrs={
                    "class": "form-input",
                    "type": "date",
                }
            ),
            "estimated_departure": forms.DateInput(
                attrs={
                    "class": "form-input",
                    "type": "date",
                }
            ),
            "number_of_people": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "min": "1",
                    "max": "50",
                }
            ),
            "number_of_children": forms.NumberInput(
                attrs={
                    "class": "form-input",
                    "min": "0",
                    "max": "20",
                }
            ),
            "special_requests": forms.Textarea(
                attrs={
                    "class": "form-textarea",
                    "rows": 3,
                    "placeholder": _("¿Tienes alguna pregunta o necesidad especial?"),
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The community cannot answer without dates (nights), people and a question.
        for name in ("estimated_arrival", "estimated_departure", "number_of_people", "special_requests"):
            self.fields[name].required = True

    def clean_number_of_people(self):
        people = self.cleaned_data["number_of_people"]
        if not 1 <= people <= 100:
            raise forms.ValidationError(_("Escribe cuántas personas son (de 1 a 100)."))
        return people

    def clean_special_requests(self):
        text = self.cleaned_data["special_requests"]
        if not is_concrete_question(text):
            raise forms.ValidationError(
                _("Escribe una pregunta concreta, por ejemplo: ¿Tienen cupo para el 5 de enero?")
            )
        return text

    def clean_phone(self):
        """Validate and clean phone number."""
        phone = self.cleaned_data.get("phone", "")
        # Remove spaces, dashes, and parentheses
        cleaned_phone = re.sub(r'[\s\-\(\)]', '', phone)
        # Validate format: optional + followed by 10-15 digits
        if not re.match(r'^\+?[0-9]{10,15}$', cleaned_phone):
            raise forms.ValidationError(
                _("Número de teléfono inválido. Usa formato: +57 300 123 4567")
            )
        return phone  # Return original format for readability

    def clean(self):
        """Validate dates."""
        cleaned_data = super().clean()
        arrival = cleaned_data.get("estimated_arrival")
        departure = cleaned_data.get("estimated_departure")

        if arrival and departure and departure < arrival:
            raise forms.ValidationError(
                _("La fecha de salida debe ser posterior a la fecha de llegada")
            )

        package = cleaned_data.get("package")
        if package in PACKAGES and arrival and departure and PACKAGES[package][1] != (departure > arrival):
            self.add_error("estimated_departure", _(
                "Las fechas no coinciden con el paquete: con estadía es mínimo una noche, y la salida "
                "con guía es de un solo día."
            ))
        self.instance.services = PACKAGE_SERVICES.get(package, [])

        return cleaned_data
