from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import IssueReport, Profile, validate_profile_image


class SignupForm(UserCreationForm):
    profile_image = forms.ImageField(
        required=False,
        validators=[validate_profile_image],
        help_text="Optional. JPEG, PNG, or WebP; maximum size 5 MB.",
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username",)

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Profile.objects.create(
                user=user,
                image=self.cleaned_data.get("profile_image"),
            )
        return user


class ProfileForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_image_name = self.instance.image.name
        self._image_storage = self.instance.image.storage

    class Meta:
        model = Profile
        fields = ("image",)
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"accept": "image/jpeg,image/png,image/webp"}
            ),
        }
        help_texts = {
            "image": "JPEG, PNG, or WebP; maximum size 5 MB. "
            "Select the clear checkbox to remove your current image.",
        }

    def save(self, commit=True):
        profile = super().save(commit=commit)
        if (
            commit
            and self._original_image_name
            and self._original_image_name != profile.image.name
        ):
            self._image_storage.delete(self._original_image_name)
        return profile


class IssueReportForm(forms.ModelForm):
    class Meta:
        model = IssueReport
        fields = ["name", "category", "location", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Enter your name"}),
            "category": forms.Select(),
            "location": forms.TextInput(
                attrs={"placeholder": "Enter location"}
            ),
            "description": forms.Textarea(
                attrs={"placeholder": "Describe the problem"}
            ),
        }
