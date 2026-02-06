# oldswappy/urls.py
from django.urls import path
from .views import *

urlpatterns = [
    path("", index, name="home"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("register/", register_view, name="register"),
    path("profile/", profile_view, name="profile"),
    path("my_list/", my_listings_view, name="my_list"),
    path("create-listing/", create_listing_view, name="create-listing"),
    path("requests/", request_swap_view, name="request_swap"),
    path("swap/accept/<int:swap_id>/", accept_swap_request_view, name="accept-swap"),
    path("edit-listing/<int:pk>/", edit_listing_view, name="edit-listing"),
    path("listing/<int:pk>/", listing_detail, name="listing-detail"),
    path("listing/<int:pk>/swap/", create_swap_request_view, name="create-swap"),
    path("delete-listing/<int:pk>/", delete_listing_view, name="delete-listing"),
    path("tags/", tags_view, name="tags"),
    path("add/tag/", add_tag_view, name="add-tag"),
    path("add/category/", add_category_view, name="add-category"),
    path("tags/edit/<str:model>/<int:pk>/", edit_tag_category_view, name="edit-tag-category"),
    path("tags/delete/<str:model>/<int:pk>/", delete_tag_category_view, name="delete-tag-category"),
    path("swap-history/", swap_history_admin_view, name="admin-swap-history"),
    path("set-password/", set_password_view, name="set-password"),                                                     
]
