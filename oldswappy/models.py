from django.conf import settings
from django.db import models


# โปรไฟล์ผู้ใช้
class Profile(models.Model):
    ROLE_CHOICES = [
        ("member", "Member"),
        ("admin", "Admin"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="member")

    def __str__(self):
        return f"{self.display_name or self.user.username} ({self.role})"

    def phones(self):
        if not self.phone:
            return "ไม่มีเบอร์โทรศัพท์"

        digits = "".join(ch for ch in self.phone if ch.isdigit())

        if len(digits) == 10:
            return digits[:3] + "-" + digits[3:6] + "-" + digits[6:]
        elif len(digits) == 9:
            return digits[:2] + "-" + digits[2:5] + "-" + digits[5:]
        else:
            return digits

# หมวดหมู่หลัก
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

# แท็ก
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


# รายการสิ่งของ
class Listing(models.Model):
    class Condition(models.TextChoices):
        NEW = "new", "ใหม่"
        GOOD = "good", "สภาพดี"
        FAIR = "fair", "พอใช้"

    class Status(models.TextChoices):
        ACTIVE = "active", "เปิดใช้งาน"
        CLOSED = "closed", "ปิดประกาศ"

    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    condition = models.CharField(max_length=10, choices=Condition.choices, default="good")
    reference_price = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=Status.choices, default="active")
    tags = models.ManyToManyField(Tag, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

# รูปภาพของรายการ
class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="images")
    image = models.FileField(upload_to="image/", blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.listing.title} - {self.image.name}"


# คำขอแลกเปลี่ยน
class SwapRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "รอดำเนินการ"
        ACCEPTED = "accepted", "ยอมรับ"
        DECLINED = "declined", "ปฏิเสธ"

    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_requests")
    requester_listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="outgoing_swaps")
    target_listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="incoming_swaps")
    message = models.TextField(blank=True)
    cash_delta = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=Status.choices, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.requester.username} -> {self.target_listing.title} ({self.status})"


# ประวัติการแลกเปลี่ยน
class SwapHistory(models.Model):
    swap_request = models.OneToOneField(SwapRequest, on_delete=models.CASCADE, related_name="history")
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, related_name="swap_histories_as_requester")
    responder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, related_name="swap_histories_as_responder")
    requester_listing = models.ForeignKey(Listing, on_delete=models.CASCADE, null=True, related_name="swap_histories_as_request")
    target_listing = models.ForeignKey(Listing, on_delete=models.CASCADE, null=True, related_name="swap_histories_as_target")
    cash_delta = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-completed_at"]

    def __str__(self):
        return f"Swap {self.requester} ↔ {self.responder} ({self.completed_at:%Y-%m-%d})"
