from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from .models import *
from .forms import *
from django.contrib import messages
from django.contrib.auth.forms import SetPasswordForm

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("home")
    else:
        form = AuthenticationForm()
    return render(request, "login.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("home")

def set_password_view(request):
    if request.method == "POST":
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, "changepass.html", {"success": True})
    else:
        form = ResetPasswordForm()
    return render(request, "changepass.html", {"form": form})

@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)

            email = form.cleaned_data.get("email")
            if email and email != request.user.email:
                request.user.email = email
                request.user.save(update_fields=["email"])

            profile.save()
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)
        form.fields["email"].initial = request.user.email

    return render(request, "profile.html", {"form": form})

@login_required
def my_listings(request):
    if not request.user.groups.filter(name="Member"):
        return redirect("home")
    listings = Listing.objects.filter(owner=request.user)
    listings = listings.order_by("-created_at")
    return render(request, "my_listings.html", {"listings": listings})

def index(request):
    q = (request.GET.get("q") or "").strip()
    tag_id = (request.GET.get("tag") or "")
    sort = request.GET.get("sort") or "newest"
    condition_filter = request.GET.get("condition") or ""

    listings = Listing.objects.filter(status="active")

    if q:
        listings = listings.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if tag_id:
        listings = listings.filter(tags__id=tag_id)
    if condition_filter:
        listings = listings.filter(condition=condition_filter)

    if sort == "oldest":
        listings = listings.order_by("created_at")
    else:
        listings = listings.order_by("-created_at")

    latest = Listing.objects.order_by("-created_at")[:12]
    tags = Tag.objects.order_by("name")
    conditions = Listing.Condition.choices

    context = {
        "latest": latest,
        "listings": listings.select_related("category").prefetch_related("tags"),
        "tags": tags,
        "conditions": conditions,
        "q": q,
        "tag_id": tag_id,
        "sort": sort,
        "condition_filter": condition_filter,
    }
    return render(request, "index.html", context)


@login_required
def my_listings_view(request):
    if not request.user.groups.filter(name="Member"):
        return redirect("home")
    listings = Listing.objects.filter(owner=request.user)
    return render(request, "my_list.html", {"listings": listings})

@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            email = form.cleaned_data.get("email")
            if email and email != request.user.email:
                request.user.email = email
                request.user.save(update_fields=["email"])
            profile.save()
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)
        # form.fields["email"].initial = request.user.email
    return render(request, "profile.html", {"form": form})

@permission_required(
    [
        "oldswappy.add_listing",
        "oldswappy.change_swaprequest",
        "oldswappy.delete_swaprequest",
        "oldswappy.view_swaprequest",
    ],
    login_url="home"
)
def my_listings_view(request):
    
    listings = Listing.objects.filter(owner=request.user).order_by("-created_at")
    return render(request, "my_list.html", {"listings": listings})

@login_required
def create_listing_view(request):
    if request.method == "POST":
        form = ListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.save()
            form.save_m2m()

            for f in request.FILES.getlist("images"):
                ListingImage.objects.create(listing=listing, image=f)

            return redirect("my_list")
    else:
        form = ListingForm()
    return render(request, "create_listing.html", {"form": form})

@login_required
def edit_listing_view(request, pk):
    listing = Listing.objects.filter(pk=pk, owner=request.user).first()
    if not listing:
        return redirect("my_list")

    if request.method == "POST":
        form = EditListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            delete_ids = request.POST.getlist("delete_images")
            if delete_ids:
                ListingImage.objects.filter(id__in=delete_ids, listing=listing).delete()
            for f in request.FILES.getlist("images"):
                ListingImage.objects.create(listing=listing, image=f)
            return redirect("my_list")
    else:
        form = EditListingForm(instance=listing)

    images = listing.images.all()
    return render(request, "edit_listing.html", {"form": form, "listing": listing, "images": images})

def listing_detail(request, pk):
    listing = get_object_or_404(Listing.objects.select_related("owner", "category"), pk=pk)
    images = listing.images.all()
    profile = Profile.objects.filter(user=listing.owner).first() 

    context = {
        "listing": listing,
        "images": images,
        "profile": profile,
    }
    return render(request, "listing_detail.html", context)

@login_required
def delete_listing_view(request, pk):
    listing = get_object_or_404(Listing, pk=pk, owner=request.user)

    if request.method == "POST":
        title = listing.title
        listing.delete()
        messages.success(request, f"ลบรายการ '{title}' เรียบร้อยแล้ว ✅")
        return redirect("my_list")

    messages.error(request, "ไม่สามารถลบรายการได้")
    return redirect("my_list")

@permission_required(
    [
        "oldswappy.add_swaprequest",
        # "oldswappy.change_swaprequest",
        # "oldswappy.delete_swaprequest",
        # "oldswappy.view_swaprequest",
    ],
    login_url="home"
)
def request_swap_view(request):
    swaps = (
        SwapRequest.objects.filter(target_listing__owner=request.user)
        .select_related("requester", "requester_listing", "target_listing")
        .order_by("-created_at")
    )

    if request.method == "POST":
        swap_id = request.POST.get("swap_id")
        action = request.POST.get("action")
        swap = get_object_or_404(SwapRequest, id=swap_id, target_listing__owner=request.user)

        if action == "accept":
            swap.status = "accepted"
            swap.save()

            SwapHistory.objects.create(
                swap_request=swap,
                requester=swap.requester,
                responder=request.user,
                requester_listing=swap.requester_listing,
                target_listing=swap.target_listing,
                cash_delta=swap.cash_delta,
            )

            swap.requester_listing.status = Listing.Status.CLOSED
            swap.target_listing.status = Listing.Status.CLOSED
            swap.requester_listing.save()
            swap.target_listing.save()
            messages.success(request, "ยอมรับการแลกเปลี่ยนเรียบร้อยแล้ว")

        elif action == "decline":
            swap.status = "declined"
            swap.save()
            messages.info(request, "ปฏิเสธคำขอแลกเปลี่ยนแล้ว")
        return redirect("request_swap")
    return render(request, "request_swap.html", {"swaps": swaps})

@permission_required("oldswappy.add_swaprequest",login_url="home")
def create_swap_request_view(request, pk):
    target_listing_qs = Listing.objects.filter(id=pk, status="active")
    if not target_listing_qs.exists():
        return redirect("home")

    target_listing = target_listing_qs.first()

    if target_listing.owner == request.user:
        return redirect("listing-detail", pk=pk)

    my_listings = Listing.objects.filter(owner=request.user, status="active")

    if request.method == "POST":
        form = SwapRequestForm(request.POST)
        if form.is_valid():
            swap_request = form.save(commit=False)
            swap_request.requester = request.user
            swap_request.target_listing = target_listing
            swap_request.save()
            return redirect("listing-detail", pk=pk)
    else:
        form = SwapRequestForm()

    return render(
        request,
        "create_swap_request.html",
        {"form": form, "target_listing": target_listing, "my_listings": my_listings},
    )

@login_required
def accept_swap_request_view(request, swap_id):
    swap = get_object_or_404(SwapRequest, id=swap_id, target_listing__owner=request.user)

    if swap.status != SwapRequest.Status.PENDING:
        messages.warning(request, "คำขอนี้ถูกดำเนินการแล้ว")
        return redirect("my-swaps")

    swap.status = SwapRequest.Status.ACCEPTED
    swap.save()

    SwapHistory.objects.create(
        swap_request=swap,
        requester=swap.requester,
        responder=request.user,
        requester_listing=swap.requester_listing,
        target_listing=swap.target_listing,
        cash_delta=swap.cash_delta,
    )

    swap.requester_listing.status = Listing.Status.CLOSED
    swap.target_listing.status = Listing.Status.CLOSED
    swap.requester_listing.save()
    swap.target_listing.save()

    messages.success(request, "ยอมรับการแลกเปลี่ยนเรียบร้อยแล้ว")
    return redirect("my-swaps")

@login_required
def tags_view(request):
    if not request.user.groups.filter(name="Admin").exists():
        return redirect("home")

    if request.method == "POST":
        model = request.POST.get("model")
        name = (request.POST.get("name") or "").strip()

        if name:
            if model == "tag":
                if not Tag.objects.filter(name__iexact=name).exists():
                    Tag.objects.create(name=name)
            elif model == "category":
                if not Category.objects.filter(name__iexact=name).exists():
                    Category.objects.create(name=name)

        return redirect("tags")

    tags = Tag.objects.all().order_by("name")
    categories = Category.objects.all().order_by("name")

    return render(request, "tags.html", {"tags": tags, "categories": categories})

@permission_required("oldswappy.add_tag", login_url="home")
def add_tag_view(request):
    if not request.user.groups.filter(name="Admin").exists():
        return redirect("home")

    if request.method == "POST":
        form = TagForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("tags")
    else:
        form = TagForm()

    return render(request, "add_tag_category.html", {"form": form, "title": "เพิ่มแท็ก"})


@permission_required("oldswappy.add_category", login_url="home")
def add_category_view(request):
    if not request.user.groups.filter(name="Admin").exists():
        return redirect("home")

    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("tags")
    else:
        form = CategoryForm()

    return render(request, "add_tag_category.html", {"form": form, "title": "เพิ่มหมวดหมู่"})

@permission_required("oldswappy.change_category", login_url="home")
def edit_tag_category_view(request, model, pk):
    if not request.user.groups.filter(name="Admin"):
        return redirect("home")

    if model == "tag":
        obj = Tag.objects.filter(pk=pk).first()
    else:
        obj = Category.objects.filter(pk=pk).first()

    if not obj:
        return redirect("tags")

    if request.method == "POST":
        name = request.POST.get("name", "").strip() 
        if name:                                    
            obj.name = name                        
            obj.save()                            
        return redirect("tags")

    return render(request, "edit_tag_category.html", {"obj": obj, "model": model})

@permission_required("oldswappy.delete_category", login_url="home")
def delete_tag_category_view(request, model, pk):
    if not request.user.groups.filter(name="Admin"):
        return redirect("home")

    if model == "tag":
        obj = Tag.objects.filter(pk=pk).first()
    else:
        obj = Category.objects.filter(pk=pk).first()
    if not obj:
        return redirect("tags")
    obj.delete()
    return redirect("tags")

@login_required
def swap_history_admin_view(request):
    if not request.user.groups.filter(name="Admin"):
        return redirect("home")

    histories = (
        SwapHistory.objects
        .select_related("requester", "responder", "requester_listing", "target_listing")
        .order_by("-completed_at")
    )
    return render(request, "admin_swap_history.html", {"histories": histories})