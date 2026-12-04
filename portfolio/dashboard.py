from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ExperienceForm, ProfileForm, ProjectForm, SkillForm
from .models import (
    ContactMessage, Experience, ExperienceImage, Profile, Project, Skill,
)

staff_only = staff_member_required(login_url="dashboard_login")


def _experience_dates(o):
    start = f"{o.start_date:%b %Y}"
    end = f"{o.end_date:%b %Y}" if o.end_date else "Present"
    return f"{start} – {end}"


SECTIONS = {
    "skills": {
        "model": Skill, "form": SkillForm,
        "label": "Skill", "plural": "Skills",
        "sub": lambda o: f"{o.get_category_display()} · {o.proficiency}%",
    },
    "projects": {
        "model": Project, "form": ProjectForm,
        "label": "Project", "plural": "Projects",
        "sub": lambda o: ("Published" if o.is_published else "Draft")
        + (" · Featured" if o.featured else ""),
    },
    "experience": {
        "model": Experience, "form": ExperienceForm,
        "label": "Experience", "plural": "Experience",
        "sub": _experience_dates,
    },
}


def _cfg(section):
    cfg = SECTIONS.get(section)
    if cfg is None:
        raise Http404("Unknown section")
    return cfg


@staff_only
def home(request):
    context = {
        "active": "home",
        "counts": [
            ("Skills", "skills", Skill.objects.count()),
            ("Projects", "projects", Project.objects.count()),
            ("Experience", "experience", Experience.objects.count()),
        ],
        "unread": ContactMessage.objects.filter(is_read=False).count(),
        "recent": ContactMessage.objects.order_by("-sent_at")[:5],
        "has_profile": Profile.objects.exists(),
    }
    return render(request, "dashboard/home.html", context)


@staff_only
def profile_edit(request):
    form = ProfileForm(
        request.POST or None, request.FILES or None, instance=Profile.objects.first()
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("dashboard_home")
    return render(request, "dashboard/form.html", {
        "active": "profile", "form": form, "heading": "Edit profile",
        "back_url": "dashboard_home",
    })


@staff_only
def section_list(request, section):
    cfg = _cfg(section)
    rows = [(obj, cfg["sub"](obj)) for obj in cfg["model"].objects.all()]
    return render(request, "dashboard/list.html", {
        "active": section, "section": section, "rows": rows,
        "label": cfg["label"], "plural": cfg["plural"],
    })


@staff_only
def section_edit(request, section, pk=None):
    cfg = _cfg(section)
    instance = get_object_or_404(cfg["model"], pk=pk) if pk else None
    form = cfg["form"](request.POST or None, request.FILES or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        if section == "experience":
            for photo in form.cleaned_data.get("new_photos") or []:
                ExperienceImage.objects.create(experience=obj, image=photo)
        messages.success(request, f"{cfg['label']} saved.")
        return redirect("dashboard_list", section=section)
    photos = instance.images.all() if (section == "experience" and instance) else []
    return render(request, "dashboard/form.html", {
        "active": section, "form": form, "photos": photos,
        "section": section,
        "heading": f"{'Edit' if instance else 'Add'} {cfg['label'].lower()}",
        "back_url": "dashboard_list",
    })


@staff_only
def section_delete(request, section, pk):
    cfg = _cfg(section)
    obj = get_object_or_404(cfg["model"], pk=pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, f"{cfg['label']} deleted.")
        return redirect("dashboard_list", section=section)
    return render(request, "dashboard/confirm_delete.html", {
        "active": section, "section": section, "obj": obj, "label": cfg["label"],
    })


@staff_only
@require_POST
def experience_image_delete(request, pk):
    image = get_object_or_404(ExperienceImage, pk=pk)
    experience_id = image.experience_id
    image.delete()
    messages.success(request, "Photo removed.")
    return redirect("dashboard_edit", section="experience", pk=experience_id)


@staff_only
def messages_list(request):
    return render(request, "dashboard/messages.html", {
        "active": "messages",
        "items": ContactMessage.objects.order_by("-sent_at"),
    })


@staff_only
@require_POST
def message_toggle(request, pk):
    item = get_object_or_404(ContactMessage, pk=pk)
    item.is_read = not item.is_read
    item.save(update_fields=["is_read"])
    return redirect("dashboard_messages")


@staff_only
@require_POST
def message_delete(request, pk):
    get_object_or_404(ContactMessage, pk=pk).delete()
    messages.success(request, "Message deleted.")
    return redirect("dashboard_messages")
