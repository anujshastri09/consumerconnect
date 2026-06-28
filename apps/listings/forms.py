from django import forms
from .models import Listing, ListingImage, Category


class ListingForm(forms.ModelForm):
    images = forms.ImageField(
        required=False,
        widget=forms.ClearableFileInput(attrs={
            #'multiple': True, 
            'class': 'form-control',
            'accept': 'image/*'})
    )

    class Meta:
        model = Listing
        fields = ('title', 'category', 'listing_type', 'condition', 'price', 'is_negotiable',
                  'description', 'city', 'state')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field != 'is_negotiable':
                self.fields[field].widget.attrs['class'] = 'form-control'
        self.fields['is_negotiable'].widget.attrs['class'] = 'form-check-input'
        self.fields['category'].queryset = Category.objects.all()


class SearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'Search listings...'}))
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=False,
        empty_label='All Categories', widget=forms.Select(attrs={'class': 'form-select'}))
    listing_type = forms.ChoiceField(choices=[('', 'All Types')] + Listing.TYPE_CHOICES,
        required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    min_price = forms.DecimalField(required=False, widget=forms.NumberInput(
        attrs={'class': 'form-control', 'placeholder': 'Min price'}))
    max_price = forms.DecimalField(required=False, widget=forms.NumberInput(
        attrs={'class': 'form-control', 'placeholder': 'Max price'}))
    city = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'City'}))
