from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import ContactForm
from .models import Profile, Skill, Project, Experience


def home(request):
    context = {
        "profile": Profile.objects.first(),
        "skills": Skill.objects.all(),
        "projects": Project.objects.filter(is_published=True, featured=True)[:6],
        "experiences": Experience.objects.prefetch_related("images"),
    }
    return render(request, "portfolio/home.html", context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_published=True)
    return render(request, "portfolio/project_detail.html", {"project": project})


@require_POST
def contact(request):
    back = reverse("home") + "#contact"
    # hidden "website" field: real people leave it empty, spam bots fill it in
    if request.POST.get("website"):
        return redirect(back)
    form = ContactForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Thank you! Your message has been sent.")
    else:
        messages.error(request, "Please check your details and try again.")
    return redirect(back)
