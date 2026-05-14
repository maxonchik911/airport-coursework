from django import forms
from django.forms import inlineformset_factory
from .models import Route, Transit

class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['start_airport', 'end_airport', 'airplane', 'flight_hours', 'departure_time']
        widgets = {
            'departure_time': forms.TimeInput(attrs={'type': 'time'}),
            'flight_hours': forms.NumberInput(attrs={'step': 0.1}),
        }

# Набор форм для пересадок (1:М)
TransitFormSet = inlineformset_factory(
    Route, Transit,
    fields=['stop_number', 'airport', 'arrival_time', 'departure_time'],
    extra=3,  # показывать 3 пустых формы для добавления пересадок
    can_delete=True,
    widgets={
        'arrival_time': forms.TimeInput(attrs={'type': 'time'}),
        'departure_time': forms.TimeInput(attrs={'type': 'time'}),
    }
)