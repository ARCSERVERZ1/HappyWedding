import uuid
from django.db import models


class WeddingProfile(models.Model):
    """
    Acts as the main 'User' and 'Wedding' table.
    All other tables link back to this using 'wid'.
    """
    SIDE_CHOICES = [
        ('Bride', 'Bride'),
        ('Groom', 'Groom'),
    ]
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Completed', 'Completed'),
    ]

    # Auto-generated Wedding ID. Set as Primary Key so child tables can link directly to it.
    wid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True)
    side = models.CharField(max_length=10, choices=SIDE_CHOICES)
    bride_full_name = models.CharField(max_length=255)
    groom_full_name = models.CharField(max_length=255)
    wedding_date = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True, null=True)
    template= models.TextField(blank=True, null=True)
    wedding_link = models.URLField(blank=True, null=True)
    link_generated_at = models.DateTimeField(blank=True, null=True)
    aadhar_number = models.CharField(max_length=12, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    timestamp = models.DateTimeField(auto_now_add=True)
    site_hits = models.IntegerField(blank=True, null=True ,default=0)

    def __str__(self):
        return f"{self.bride_full_name} & {self.groom_full_name} ({self.wid})"


class WeddingPage(models.Model):
    STATUS_CHOICES = [
        ('Loaded', 'Loaded'),
        ('Draft', 'Draft'),
        ('Disabled', 'Disabled'),
    ]

    # Changed from OneToOneField to ForeignKey to allow multiple configurations
    wid = models.ForeignKey(WeddingProfile, on_delete=models.CASCADE, related_name='wedding_pages')

    bride_name = models.CharField(max_length=150)
    groom_name = models.CharField(max_length=150)
    event_datetime = models.DateTimeField(null=True, blank=True)
    venue_name = models.CharField(max_length=255)
    venue_address = models.TextField()
    venue_location = models.URLField(blank=True, null=True, help_text="Google Maps URL")
    invite_quote = models.TextField(blank=True, null=True)
    footer_message = models.CharField(max_length=255, blank=True, null=True)
    venue_image_path = models.CharField(max_length=255, blank=True, null=True)
    carousel_message = models.TextField(blank=True, null=True)
    wedding_call = models.TextField(blank=True, null=True)  # Renamed from carousel_images
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')

    def __str__(self):
        return f"Wedding Page Config: {self.bride_name} & {self.groom_name} ({self.status})"

class WeddingEvent(models.Model):
    """
    Table for multiple events (e.g., Haldi, Sangeet, Reception).
    """
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Cancelled', 'Cancelled'),
        ('Completed', 'Completed'),
    ]

    # ForeignKey allows multiple events per WeddingProfile (wid)
    wid = models.ForeignKey(WeddingProfile, on_delete=models.CASCADE, related_name='events')
    event_name = models.CharField(max_length=150)
    event_time = models.DateTimeField()
    address = models.TextField()
    special_mentions = models.CharField(blank=True, null=True)
    loc_link = models.URLField(blank=True, null=True, help_text="Google Maps URL")
    order = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')

    def __str__(self):
        return f"{self.event_name} - {self.wid}"


class Contact(models.Model):
    """
    Table for key contacts (parents, siblings, event managers).
    """
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    # ForeignKey allows multiple contacts per WeddingProfile (wid)
    wid = models.ForeignKey(WeddingProfile, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=150)
    relation = models.CharField(max_length=100, help_text="e.g., Brother of Groom")
    phone_number = models.CharField(max_length=17)
    side = models.CharField(max_length=17 , help_text="Groom side or Bride side")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    def __str__(self):
        return f"{self.name} ({self.relation})"

from django.db import models

class WeddingCarousel(models.Model):
    """
    Table for storing multiple slider/carousel images for the wedding page.
    """
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    # ForeignKey allows multiple carousel images per WeddingProfile (wid)
    wid = models.ForeignKey(WeddingProfile, on_delete=models.CASCADE, related_name='carousel_images')

    image_name = models.CharField(max_length=150, blank=True, null=True)

    # Using ImageField for uploading files from local device/gallery
    image_path = models.ImageField(upload_to='media/wedding_carousel/', blank=True, null=True)

    # PositiveIntegerField for sorting items
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first in the carousel")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Carousel Image {self.order} for {self.wid.id if hasattr(self.wid, 'id') else self.wid}"


from django.db import models

class WeddingMemoryWall(models.Model):
    SIDE_CHOICES = [
        ("Bride Family", "Bride Family"),
        ("Groom Family", "Groom Family"),
        ("Bride Friend", "Bride Friend"),
        ("Groom Friend", "Groom Friend"),
        ("Bride Relative", "Bride Relative"),
        ("Groom Relative", "Groom Relative"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [
        ("Active", "Active"),
        ("Hidden", "Hidden"),
        ("Deleted", "Deleted"),
    ]

    uid = models.AutoField(primary_key=True)

    wid = models.ForeignKey(
        "WeddingProfile",
        on_delete=models.CASCADE,
        db_column="wid",
        related_name="memory_wall"
    )

    username = models.CharField(
        max_length=100,
        default="Anonymous"
    )

    side = models.CharField(
        max_length=20,
        choices=SIDE_CHOICES,
        default="Guest"
    )

    message = models.TextField()

    timestamp = models.DateTimeField(auto_now_add=True)

    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="Active"
    )

    ip_address = models.CharField(
        max_length=20,
    )

    class Meta:
        db_table = "wedding_memory_wall"
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.username} - {self.wid_id}"


class FeatureList(models.Model):
    STATUS_CHOICES = [
        (2, "Inactive"),
        (1, "Active"),
    ]

    uid = models.AutoField(primary_key=True)

    feature_name = models.CharField(
        max_length=100,
        unique=True
    )

    status = models.IntegerField(
        choices=STATUS_CHOICES,
        default=2
    )

    def __str__(self):
        return self.feature_name

    class Meta:
        db_table = "features_list"
        ordering = ["feature_name"]

class ProfileFeature(models.Model):
    STATUS_CHOICES = [
        (2, "Disabled"),
        (1, "Enabled"),
    ]

    uid = models.AutoField(primary_key=True)

    wid = models.ForeignKey(
        WeddingProfile,
        on_delete=models.CASCADE,
        db_column="wid",
        related_name="profile_features"
    )

    feature = models.ForeignKey(
        FeatureList,
        on_delete=models.CASCADE,
        db_column="feature_uid"
    )

    parameter = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    status = models.IntegerField(
        choices=STATUS_CHOICES,
        default=2
    )

    class Meta:
        db_table = "profile_features"
        unique_together = ("wid", "feature")