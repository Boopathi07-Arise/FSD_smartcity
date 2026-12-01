from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from PIL import Image, UnidentifiedImageError


MAX_PROFILE_IMAGE_SIZE = 5 * 1024 * 1024
PROFILE_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_profile_image(image):
    if image.size > MAX_PROFILE_IMAGE_SIZE:
        raise ValidationError("Profile images must be 5 MB or smaller.")

    uploaded_image = getattr(image, "image", None)
    if uploaded_image is not None:
        image_format = uploaded_image.format
    else:
        try:
            with Image.open(image) as decoded_image:
                image_format = decoded_image.format
        except (OSError, UnidentifiedImageError, ValueError) as error:
            raise ValidationError("Upload a valid image.") from error

    if image_format not in PROFILE_IMAGE_FORMATS:
        raise ValidationError("Upload a JPEG, PNG, or WebP image.")


def profile_image_upload_path(instance, filename):
    return f"profile_images/{instance.user_id}/{filename}"


class IssueReport(models.Model):
    class Category(models.TextChoices):
        ROAD = "road", "Road Maintenance"
        LIGHTS = "lights", "Street Lights"
        WASTE = "waste", "Waste Management"
        WATER = "water", "Water Services"

    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=Category.choices)
    location = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_category_display()} report from {self.name}"


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    image = models.ImageField(
        upload_to=profile_image_upload_path,
        blank=True,
        validators=[validate_profile_image],
    )

    def __str__(self):
        return f"{self.user.get_username()}'s profile"
