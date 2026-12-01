from django.shortcuts import render

# Create your views here.
# portfolio/views.py
from django.shortcuts import render, get_object_or_404
from .models import Profile, Skill, Project, Experience


def home(request):
    context = {
        "profile": Profile.objects.first(),
        "skills": Skill.objects.all(),
        "projects": Project.objects.filter(is_published=True, featured=True)[:6],
        "experiences": Experience.objects.all(),
    }
    return render(request, "portfolio/home.html", context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_published=True)
    return render(request, "portfolio/project_detail.html", {"project": project})