from django import forms
from .models import FoundItem


class FoundItemForm(forms.ModelForm):
    class Meta:
        model = FoundItem
        fields = [
            "item_name",
            "category",
            "description",
            "location_found",
            "date_found",
            "status",
            "reported_by",
            "claimed_by",
        ]
        widgets = {
            "item_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g., Black Leather Wallet",
            }),
            "category": forms.Select(attrs={
                "class": "form-select",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Color, brand, or identifying details",
            }),
            "location_found": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g., University Library 2nd Floor",
            }),
            "date_found": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
            "reported_by": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Name of finder or staff",
            }),
            "claimed_by": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Name of claimant (if claimed)",
            }),
        }

    def clean_item_name(self):
        item_name = self.cleaned_data.get("item_name", "").strip()
        if not item_name:
            raise forms.ValidationError("Item name is required.")
        return item_name

    def clean_location_found(self):
        location_found = self.cleaned_data.get("location_found", "").strip()
        if not location_found:
            raise forms.ValidationError("Location found is required.")
        return location_found
