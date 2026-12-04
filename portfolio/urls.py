from django.contrib.auth import views as auth_views
from django.urls import path

from . import dashboard, views
from .forms import StaffAuthenticationForm

urlpatterns = [
    path("", views.home, name="home"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("contact/", views.contact, name="contact"),

    # staff dashboard
    path("dashboard/login/", auth_views.LoginView.as_view(
        template_name="dashboard/login.html",
        authentication_form=StaffAuthenticationForm,
    ), name="dashboard_login"),
    path("dashboard/logout/", auth_views.LogoutView.as_view(), name="dashboard_logout"),
    path("dashboard/", dashboard.home, name="dashboard_home"),
    path("dashboard/profile/", dashboard.profile_edit, name="dashboard_profile"),
    path("dashboard/messages/", dashboard.messages_list, name="dashboard_messages"),
    path("dashboard/messages/<int:pk>/toggle/", dashboard.message_toggle, name="dashboard_message_toggle"),
    path("dashboard/messages/<int:pk>/delete/", dashboard.message_delete, name="dashboard_message_delete"),
    path("dashboard/photos/<int:pk>/delete/", dashboard.experience_image_delete, name="dashboard_photo_delete"),
    path("dashboard/<str:section>/", dashboard.section_list, name="dashboard_list"),
    path("dashboard/<str:section>/add/", dashboard.section_edit, name="dashboard_add"),
    path("dashboard/<str:section>/<int:pk>/edit/", dashboard.section_edit, name="dashboard_edit"),
    path("dashboard/<str:section>/<int:pk>/delete/", dashboard.section_delete, name="dashboard_delete"),
]
