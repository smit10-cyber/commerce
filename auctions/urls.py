from django.urls import path
from django.shortcuts import render, get_object_or_404
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create", views.create_listing, name="create"),
    path("listings/<int:listing_id>", views.listing_page, name="listing"),
    path("listings/<int:listing_id>/watchlist", views.toggle_watchlist, name="watchlist"),
    path("watchlist", views.watchlist_page, name="watchlist_page"),
    path("listings/<int:listing_id>/bid", views.place_bid, name="bid"),
    path("listings/<int:listing_id>/close", views.close_auction, name="close"),
    path("listings/<int:listing_id>/comment", views.add_comment, name="comment"),
    path("categories", views.categories_page, name="categories"),
path("categories/<str:category_name>", views.category_listings, name="category_listings"),
]
