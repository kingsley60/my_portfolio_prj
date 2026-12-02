from django import forms
from django.contrib import admin

from .models import (
    Profile, Skill, Project, Experience, ExperienceImage, ContactMessage,
)


class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        clean_one = super().clean
        if isinstance(data, (list, tuple)):
            return [clean_one(d, initial) for d in data]
        return [clean_one(data, initial)]


class ExperienceAdminForm(forms.ModelForm):
    new_photos = MultipleFileField(
        required=False,
        label="Add photos",
        help_text="Select several images at once (hold Cmd to pick more than one).",
    )

    class Meta:
        model = Experience
        fields = "__all__"


class ExperienceImageInline(admin.TabularInline):
    model = ExperienceImage
    extra = 3
    fields = ("image", "caption", "order")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not Profile.objects.exists()


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "proficiency", "order")
    list_editable = ("proficiency", "order")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "featured", "is_published", "created_at")
    list_filter = ("featured", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("tech_stack",)


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    form = ExperienceAdminForm
    inlines = [ExperienceImageInline]
    list_display = ("role", "organization", "start_date", "end_date")

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        for photo in form.cleaned_data.get("new_photos") or []:
            if photo:
                ExperienceImage.objects.create(
                    experience=form.instance, image=photo
                )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "sent_at", "is_read")
    list_filter = ("is_read",)
