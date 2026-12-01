from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path, re_path
from django.views.static import serve

from cityapp import views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/profile/", views.manage_profile, name="profile"),
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("report/", views.report_issue, name="report"),
    path("contact/", views.contact, name="contact"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("manage/reports/", views.manage_reports, name="manage_reports"),
    path(
        "manage/reports/new/",
        views.edit_report,
        name="create_report",
    ),
    path(
        "manage/reports/<int:pk>/edit/",
        views.edit_report,
        name="edit_report",
    ),
    path(
        "manage/reports/<int:pk>/delete/",
        views.delete_report,
        name="delete_report",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA_FILES:
    urlpatterns.append(
        re_path(
            r"^media/(?P<path>.*)$",
            serve,
            {"document_root": settings.MEDIA_ROOT},
        )
    )
