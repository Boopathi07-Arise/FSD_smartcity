from io import BytesIO
from tempfile import TemporaryDirectory

from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import (
    MAX_PROFILE_IMAGE_SIZE,
    IssueReport,
    Profile,
    validate_profile_image,
)


def make_test_image(image_format="PNG"):
    image = Image.new("RGB", (16, 16), color="teal")
    image_file = BytesIO()
    image.save(image_file, format=image_format)
    return SimpleUploadedFile(
        f"avatar.{image_format.lower()}",
        image_file.getvalue(),
        content_type=f"image/{image_format.lower()}",
    )


class SiteViewTests(TestCase):
    def test_public_pages_render(self):
        for page in ("home", "services", "contact", "report"):
            with self.subTest(page=page):
                response = self.client.get(reverse(page))
                self.assertEqual(response.status_code, 200)

    def test_city_services_are_paginated(self):
        first_page = self.client.get(reverse("services"))
        first_page_services = first_page.context["services"]
        self.assertEqual(len(first_page_services), 4)
        self.assertEqual(first_page_services.paginator.count, 8)
        self.assertContains(first_page, "Showing 1")
        self.assertContains(first_page, "of")
        self.assertContains(first_page, "8 services.")
        self.assertContains(first_page, "?page=2")

        second_page = self.client.get(reverse("services"), {"page": 2})
        second_page_services = second_page.context["services"]
        self.assertEqual(len(second_page_services), 4)
        self.assertContains(second_page, "Page 2 of 2")
        self.assertContains(second_page, "?page=1")

        invalid_page = self.client.get(
            reverse("services"), {"page": "not-a-page"}
        )
        self.assertEqual(invalid_page.context["services"].number, 1)

    def test_report_submission_is_saved(self):
        response = self.client.post(
            reverse("report"),
            {
                "name": "Asha Kumar",
                "category": IssueReport.Category.ROAD,
                "location": "Central Road",
                "description": "A large pothole needs repair.",
            },
        )
        self.assertRedirects(response, reverse("report"))
        self.assertEqual(IssueReport.objects.count(), 1)

    def test_invalid_report_is_not_saved(self):
        response = self.client.post(reverse("report"), {})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(IssueReport.objects.count(), 0)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

    def test_report_management_requires_staff(self):
        self.assertRedirects(
            self.client.get(reverse("manage_reports")),
            f"{reverse('admin:login')}?next={reverse('manage_reports')}",
        )
        citizen = get_user_model().objects.create_user(
            username="citizen", password="test-password"
        )
        self.client.force_login(citizen)
        self.assertRedirects(
            self.client.get(reverse("manage_reports")),
            f"{reverse('admin:login')}?next={reverse('manage_reports')}",
        )

    def test_staff_can_view_report_crud_pages_and_navigation(self):
        staff = get_user_model().objects.create_user(
            username="reportmanager",
            password="StrongPassword123!",
            is_staff=True,
        )
        report = IssueReport.objects.create(
            name="Asha Kumar",
            category=IssueReport.Category.ROAD,
            location="Central Road",
            description="A large pothole needs repair.",
        )
        self.client.force_login(staff)

        response = self.client.get(reverse("manage_reports"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manage Reports")
        self.assertContains(response, reverse("create_report"))
        self.assertContains(response, reverse("edit_report", args=[report.pk]))
        self.assertContains(
            response, reverse("delete_report", args=[report.pk])
        )
        self.assertEqual(
            self.client.get(reverse("create_report")).status_code, 200
        )
        self.assertEqual(
            self.client.get(
                reverse("edit_report", args=[report.pk])
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("delete_report", args=[report.pk])
            ).status_code,
            200,
        )

    def test_staff_report_list_is_paginated(self):
        staff = get_user_model().objects.create_user(
            username="paginationmanager",
            is_staff=True,
        )
        reports = [
            IssueReport(
                name=f"Citizen {number}",
                category=IssueReport.Category.ROAD,
                location=f"Location {number}",
                description=f"Report {number}",
            )
            for number in range(12)
        ]
        IssueReport.objects.bulk_create(reports)
        self.client.force_login(staff)

        first_page = self.client.get(reverse("manage_reports"))
        first_page_reports = first_page.context["reports"]
        self.assertEqual(len(first_page_reports), 10)
        self.assertEqual(first_page_reports.paginator.count, 12)
        self.assertContains(first_page, "Showing 1–10 of 12 reports.")
        self.assertContains(first_page, "?page=2")

        second_page = self.client.get(
            reverse("manage_reports"), {"page": 2}
        )
        second_page_reports = second_page.context["reports"]
        self.assertEqual(len(second_page_reports), 2)
        self.assertFalse(
            set(first_page_reports.object_list.values_list("pk", flat=True))
            & set(second_page_reports.object_list.values_list("pk", flat=True))
        )
        self.assertContains(second_page, "Page 2 of 2")
        self.assertContains(second_page, "?page=1")

        invalid_page = self.client.get(
            reverse("manage_reports"), {"page": "not-a-page"}
        )
        self.assertEqual(invalid_page.context["reports"].number, 2)

    def test_staff_can_create_update_and_delete_reports(self):
        staff = get_user_model().objects.create_user(
            username="staff", password="test-password", is_staff=True
        )
        self.client.force_login(staff)
        report_data = {
            "name": "Asha Kumar",
            "category": IssueReport.Category.ROAD,
            "location": "Central Road",
            "description": "A large pothole needs repair.",
        }

        response = self.client.post(reverse("create_report"), report_data)
        self.assertRedirects(response, reverse("manage_reports"))
        report = IssueReport.objects.get()
        self.assertEqual(report.location, "Central Road")

        report_data["location"] = "Main Street"
        response = self.client.post(
            reverse("edit_report", args=[report.pk]), report_data
        )
        self.assertRedirects(response, reverse("manage_reports"))
        report.refresh_from_db()
        self.assertEqual(report.location, "Main Street")

        self.client.get(reverse("delete_report", args=[report.pk]))
        self.assertTrue(IssueReport.objects.filter(pk=report.pk).exists())
        response = self.client.post(reverse("delete_report", args=[report.pk]))
        self.assertRedirects(response, reverse("manage_reports"))
        self.assertFalse(IssueReport.objects.filter(pk=report.pk).exists())

    def test_login_and_admin_pages_are_available(self):
        self.assertEqual(
            self.client.get(reverse("login")).status_code, 200
        )
        self.assertEqual(
            self.client.get(reverse("admin:login")).status_code, 200
        )

    def test_home_shows_login_and_signup_links(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Log in")
        self.assertContains(response, "Create account")

    def test_home_shows_staff_sign_in_link(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Staff sign in")
        self.assertContains(response, "Sign in to manage reports")
        self.assertContains(response, reverse("manage_reports"))

    def test_staff_sign_in_returns_to_report_management(self):
        staff = get_user_model().objects.create_user(
            username="stafflogin",
            password="StrongPassword123!",
            is_staff=True,
        )
        response = self.client.get(reverse("manage_reports"))
        self.assertRedirects(
            response,
            f"{reverse('admin:login')}?next={reverse('manage_reports')}",
        )

        response = self.client.post(
            reverse("admin:login"),
            {
                "username": staff.username,
                "password": "StrongPassword123!",
                "next": reverse("manage_reports"),
            },
        )
        self.assertRedirects(response, reverse("manage_reports"))
        self.assertEqual(
            self.client.get(reverse("manage_reports")).status_code, 200
        )

    def test_signup_creates_account_then_user_can_log_in(self):
        credentials = {
            "username": "newcitizen",
            "password1": "City!Account2026",
            "password2": "City!Account2026",
        }
        response = self.client.post(reverse("signup"), credentials)
        self.assertRedirects(response, reverse("login"))
        self.assertTrue(
            get_user_model().objects.filter(username="newcitizen").exists()
        )

        response = self.client.post(
            reverse("login"),
            {
                "username": credentials["username"],
                "password": credentials["password1"],
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.assertIn("_auth_user_id", self.client.session)

        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "mismatch",
                "password1": "City!Account2026",
                "password2": "Different!Password2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The two password fields didn’t match.")
        self.assertFalse(
            get_user_model().objects.filter(username="mismatch").exists()
        )

    def test_logout_requires_post(self):
        response = self.client.get(reverse("logout"))
        self.assertEqual(response.status_code, 405)


class ProfileImageTests(TestCase):
    def test_signup_accepts_profile_image(self):
        with TemporaryDirectory() as media_root:
            with self.settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("signup"),
                    {
                        "username": "imagecitizen",
                        "password1": "City!Account2026",
                        "password2": "City!Account2026",
                        "profile_image": make_test_image(),
                    },
                )

                self.assertRedirects(response, reverse("login"))
                profile = Profile.objects.get(user__username="imagecitizen")
                self.assertTrue(profile.image)
                self.assertTrue(profile.image.storage.exists(profile.image.name))

    def test_signup_rejects_unsupported_image_format(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "gifcitizen",
                "password1": "City!Account2026",
                "password2": "City!Account2026",
                "profile_image": make_test_image("GIF"),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Upload a JPEG, PNG, or WebP image.")
        self.assertFalse(
            get_user_model().objects.filter(username="gifcitizen").exists()
        )

    def test_profile_image_size_limit_is_validated(self):
        oversized_image = SimpleUploadedFile(
            "large.png",
            b"x" * (MAX_PROFILE_IMAGE_SIZE + 1),
        )

        with self.assertRaisesMessage(
            ValidationError, "Profile images must be 5 MB or smaller."
        ):
            validate_profile_image(oversized_image)

    def test_user_can_replace_and_remove_profile_image(self):
        user = get_user_model().objects.create_user(
            username="profileowner",
            password="City!Account2026",
        )
        self.client.force_login(user)

        with TemporaryDirectory() as media_root:
            with self.settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("profile"),
                    {"image": make_test_image()},
                )
                self.assertRedirects(response, reverse("profile"))
                profile = Profile.objects.get(user=user)
                first_image = profile.image.name
                self.assertTrue(profile.image.storage.exists(first_image))

                response = self.client.post(
                    reverse("profile"),
                    {"image": make_test_image("JPEG")},
                )
                self.assertRedirects(response, reverse("profile"))
                profile.refresh_from_db()
                self.assertNotEqual(profile.image.name, first_image)
                second_image = profile.image.name
                self.assertFalse(profile.image.storage.exists(first_image))

                response = self.client.post(
                    reverse("profile"),
                    {"image-clear": "on"},
                )
                self.assertRedirects(response, reverse("profile"))
                profile.refresh_from_db()
                self.assertFalse(profile.image)
                self.assertFalse(profile.image.storage.exists(second_image))
