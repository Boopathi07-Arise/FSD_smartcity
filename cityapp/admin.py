from django.contrib import admin

from .models import IssueReport, Profile


@admin.register(IssueReport)
class IssueReportAdmin(admin.ModelAdmin):
    list_display = ("category", "name", "location", "created_at")
    list_filter = ("category", "created_at")
    search_fields = ("name", "location", "description")
    readonly_fields = ("created_at",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "image")
    search_fields = ("user__username",)
