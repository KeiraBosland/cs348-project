from django import forms
from .models import FountainReview, WaterFountain, Building, Tag

class FountainReviewForm(forms.ModelForm):
    # 1. Reviewer handle
    purdue_username = forms.CharField(
        max_length=50,
        label="Your Purdue Username",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. purduepete'})
    )

    # 2. Location details
    building = forms.ModelChoiceField(
        queryset=Building.objects.all(),
        empty_label="-- Select Building --",
        label="Building"
    )
    floor_number = forms.IntegerField(
        min_value=-2,
        max_value=12,
        initial=1,
        label="Floor Number",
        widget=forms.NumberInput(attrs={'placeholder': 'e.g. 1'})
    )
    location_description = forms.CharField(
        max_length=200,
        label="Location Description",
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Near room B158, outside restrooms'})
    )

    # 3. Fountain hardware specs
    fountain_type = forms.ChoiceField(
        choices=WaterFountain.FOUNTAIN_TYPES,
        initial='ELKAY_EZH2O',
        label="Fountain Type"
    )

    # 4. Multi-select Tags
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Tags / Features"
    )

    class Meta:
        model = FountainReview
        # Note: 'fountain' and 'reviewer' are excluded because the custom fields above construct them
        fields = ['chill_rating', 'taste_rating', 'filter_status', 'tags', 'review_text']
        widgets = {
            'chill_rating': forms.NumberInput(attrs={'min': 1, 'max': 5, 'placeholder': '1 (Warm) - 5 (Glacier)'}),
            'taste_rating': forms.NumberInput(attrs={'min': 1, 'max': 5, 'placeholder': '1 (Undrinkable) - 5 (Crisp)'}),
            'review_text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Leave any additional tasting notes...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            if self.instance.reviewer:
                self.fields['purdue_username'].initial = self.instance.reviewer.purdue_username
            if self.instance.fountain:
                self.fields['building'].initial = self.instance.fountain.building
                self.fields['floor_number'].initial = self.instance.fountain.floor_number
                self.fields['location_description'].initial = self.instance.fountain.location_description
                self.fields['fountain_type'].initial = self.instance.fountain.fountain_type
