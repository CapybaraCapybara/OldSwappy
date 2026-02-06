from django import forms
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from .models import *
from django.contrib.auth.models import User

# User = get_user_model()

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    groups = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        label="Role",
        widget=forms.Select(attrs={"class": "form-select"})
    )
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2", "groups")

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("อีเมลนี้ถูกใช้แล้ว")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            groups = self.cleaned_data["groups"]
            user.groups.add(groups)
        return user

class ResetPasswordForm(forms.ModelForm):
    new_password = forms.CharField(
        label="รหัสผ่านใหม่",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "รหัสผ่านใหม่"}),
    )
    confirm_password = forms.CharField(
        label="ยืนยันรหัสผ่านใหม่",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "ยืนยันรหัสผ่านใหม่"}),
    )

    class Meta:
        model = User
        fields = ["username"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control", "placeholder": "ชื่อผู้ใช้"})
        }

    def clean(self):
        cleaned = super().clean()
        p1 = (cleaned.get("new_password") or "").strip()
        p2 = (cleaned.get("confirm_password") or "").strip()

        if p1 and p2 and p1 != p2:
            self.add_error("confirm_password", "รหัสผ่านใหม่ไม่ตรงกัน")

        username = cleaned.get("username")
        if username and not User.objects.filter(username=username).exists():
            self.add_error("username", "ไม่พบบัญชีผู้ใช้นี้")
            
        if p1:
            try:
                validate_password(p1)
            except ValidationError as e:
                self.add_error("new_password", e.messages[0])
        return cleaned

    def save(self, commit=True):
        user = User.objects.get(username=self.cleaned_data["username"])
        user.set_password(self.cleaned_data["new_password"])
        if commit:
            user.save()
        return user

class ProfileForm(ModelForm):
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "อีเมล"}),
        help_text="อัปเดตอีเมลสำหรับบัญชีเข้าสู่ระบบ",
        label="อีเมล",
    )

    class Meta:
        model = Profile
        fields = ["display_name", "phone", "email"]
        widgets = {
            "display_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "ชื่อที่แสดง"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "เบอร์ติดต่อ"}),
        }

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if phone and not phone.isdigit():
            raise ValidationError("เบอร์โทรต้องเป็นตัวเลขเท่านั้น")
        if phone and len(phone) < 9:
            raise ValidationError("เบอร์โทรต้องมีอย่างน้อย 9 หลัก")
        return phone

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if email and "@" not in email:
            raise ValidationError("กรุณากรอกอีเมลให้ถูกต้อง")
        return email


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ["category", "title", "description", "condition", "reference_price", "tags"]
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "condition": forms.Select(attrs={"class": "form-select"}),
            "reference_price": forms.NumberInput(attrs={"class": "form-control"}),
            "tags": forms.SelectMultiple(attrs={"class": "form-select"}),
        }
        
class EditListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ["category", "title", "description", "condition", "reference_price", "tags"]
        widgets = {
            "category": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "condition": forms.Select(attrs={"class": "form-select"}),
            "reference_price": forms.NumberInput(attrs={"class": "form-control"}),
            "tags": forms.SelectMultiple(attrs={"class": "form-select"}),
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if not title:
            raise ValidationError("กรุณากรอกชื่อรายการ")
        return title

    def clean_reference_price(self):
        price = self.cleaned_data.get("reference_price")
        if price is not None and price < 0:
            raise ValidationError("ราคาต้องเป็นจำนวนบวกเท่านั้น")
        return price

class SwapRequestForm(forms.ModelForm):
    requester_listing = forms.ModelChoiceField(
        label="ของที่จะนำมาแลก",
        queryset=Listing.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"}),
        required=True,
    )

    message = forms.CharField(
        label="ข้อความถึงเจ้าของประกาศ",
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "ข้อความถึงเจ้าของประกาศ (ถ้ามี)",
            }
        ),
    )

    cash_delta = forms.IntegerField(
        label="ส่วนต่างราคา (บาท)",
        min_value=0,
        initial=0,
        widget=forms.NumberInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = SwapRequest
        fields = ["requester_listing", "message", "cash_delta"]

    def clean_requester_listing(self):
        listing = self.cleaned_data.get("requester_listing")
        if listing and listing.status != Listing.Status.ACTIVE:
            raise ValidationError("ไม่สามารถเลือกสิ่งของที่ปิดประกาศแล้วได้")
        return listing

    def clean_cash_delta(self):
        cash = self.cleaned_data.get("cash_delta")
        if cash is None:
            raise ValidationError("กรุณากรอกส่วนต่างราคา (บาท)")
        if cash < 0:
            raise ValidationError("ส่วนต่างราคาไม่สามารถติดลบได้")
        return cash

    def clean(self):
        cleaned = super().clean()
        requester_listing = cleaned.get("requester_listing")
        if requester_listing and requester_listing.owner is None:
            raise ValidationError("ไม่พบเจ้าของสิ่งของที่เลือก")
        return cleaned

class SwapRequestForm(forms.ModelForm):
    class Meta:
        model = SwapRequest
        fields = ["requester_listing", "message", "cash_delta"]
        widgets = {
            "requester_listing": forms.HiddenInput(),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "cash_delta": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
        }

    def clean_cash_delta(self):
        value = self.cleaned_data.get("cash_delta")
        if value is None:
            return 0
        if value < 0:
            raise ValidationError("ส่วนต่างราคาต้องไม่ติดลบ")
        return value

class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "ชื่อแท็ก",
                }
            )
        }

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if not name:
            raise ValidationError("กรุณากรอกชื่อแท็ก")
        if Tag.objects.filter(name__iexact=name).exists():
            raise ValidationError("มีแท็กนี้อยู่แล้ว")
        return name

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "ชื่อหมวดหมู่",
                }
            )
        }

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if not name:
            raise ValidationError("กรุณากรอกชื่อหมวดหมู่")
        if Category.objects.filter(name__iexact=name).exists():
            raise ValidationError("มีหมวดหมู่นี้อยู่แล้ว")
        return name