from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IssueReportForm, ProfileForm, SignupForm
from .models import IssueReport, Profile


REPORTS_PER_PAGE = 10
SERVICES_PER_PAGE = 4

CITY_SERVICES = [
    {"icon": "💡", "name": "Street Lights", "description": "Report damaged street lights."},
    {"icon": "🗑️", "name": "Waste Management", "description": "Report garbage problems."},
    {"icon": "🚧", "name": "Road Maintenance", "description": "Report potholes and road damage."},
    {"icon": "💧", "name": "Water Services", "description": "Report water leaks."},
    {"icon": "🏥", "name": "Public Health", "description": "Find health facilities and services."},
    {"icon": "🌳", "name": "Parks and Recreation", "description": "Explore parks and recreation programs."},
    {"icon": "🚌", "name": "Public Transit", "description": "View routes and transit information."},
    {"icon": "📋", "name": "Permits and Licenses", "description": "Apply for city permits and licenses."},
]


def home(request):
    return render(request, "cityapp/home.html")


def services(request):
    services = Paginator(
        CITY_SERVICES,
        SERVICES_PER_PAGE,
    ).get_page(request.GET.get("page"))
    return render(
        request,
        "cityapp/services.html",
        {"services": services},
    )


def contact(request):
    return render(request, "cityapp/contact.html")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = SignupForm(
        request.POST or None,
        request.FILES or None,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your account is ready. Please log in.")
        return redirect("login")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def manage_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=profile,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile image has been updated.")
        return redirect("profile")
    return render(
        request,
        "cityapp/profile.html",
        {"form": form, "profile": profile},
    )


def report_issue(request):
    if request.method == "POST":
        form = IssueReportForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your report has been submitted.")
            return redirect("report")
    else:
        form = IssueReportForm()
    return render(request, "cityapp/report.html", {"form": form})


@login_required
def dashboard(request):
    reports = IssueReport.objects.all()[:10]
    return render(request, "cityapp/dashboard.html", {"reports": reports})


@staff_member_required
def manage_reports(request):
    paginator = Paginator(
        IssueReport.objects.order_by("-created_at", "-pk"),
        REPORTS_PER_PAGE,
    )
    try:
        int(request.GET.get("page", 1))
    except (TypeError, ValueError):
        reports = paginator.page(paginator.num_pages)
    else:
        reports = paginator.get_page(request.GET.get("page"))
    return render(
        request, "cityapp/manage_reports.html", {"reports": reports}
    )


@staff_member_required
def edit_report(request, pk=None):
    report = get_object_or_404(IssueReport, pk=pk) if pk else None
    form = IssueReportForm(
        request.POST or None,
        instance=report,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            "Report updated." if report else "Report created.",
        )
        return redirect("manage_reports")
    return render(
        request,
        "cityapp/report_form.html",
        {"form": form, "report": report},
    )


@staff_member_required
def delete_report(request, pk):
    report = get_object_or_404(IssueReport, pk=pk)
    if request.method == "POST":
        report.delete()
        messages.success(request, "Report deleted.")
        return redirect("manage_reports")
    return render(
        request, "cityapp/report_confirm_delete.html", {"report": report}
    )
