from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.text import slugify

from .models import ContactMessage, Experience, Profile, Project, Skill


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message"]


class StaffAuthenticationForm(AuthenticationForm):
    """Login form that only lets staff accounts into the dashboard."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError(
                "This account does not have dashboard access.", code="no_access"
            )


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        clean_one = super().clean
        if isinstance(data, (list, tuple)):
            return [clean_one(d, initial) for d in data]
        return [clean_one(data, initial)]


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["full_name", "headline", "bio", "photo", "email",
                  "github_url", "linkedin_url", "resume"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 8})}


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ["name", "category", "proficiency", "order"]


class ProjectForm(forms.ModelForm):
    slug = forms.SlugField(
        required=False, help_text="Leave blank to create it from the title."
    )

    class Meta:
        model = Project
        fields = ["title", "slug", "summary", "description", "image", "tech_stack",
                  "live_url", "repo_url", "featured", "is_published"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 8}),
            "tech_stack": forms.SelectMultiple(attrs={"size": 6}),
        }
        help_texts = {"tech_stack": "Hold Cmd (Mac) or Ctrl to select several skills."}

    def clean(self):
        data = super().clean()
        slug = data.get("slug") or slugify(data.get("title") or "")
        data["slug"] = slug
        if slug:
            qs = Project.objects.filter(slug=slug)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error("slug", "Another project already uses this slug.")
        return data


class ExperienceForm(forms.ModelForm):
    new_photos = MultipleImageField(
        required=False,
        label="Add photos",
        help_text="You can select several images at once.",
    )

    class Meta:
        model = Experience
        fields = ["role", "organization", "description", "start_date", "end_date"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "start_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "end_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }
        help_texts = {"end_date": "Leave blank if this is ongoing."}
