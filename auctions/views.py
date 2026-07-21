from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from decimal import Decimal

from .models import User, Listing, Bid, Comment


def index(request):
    listings = Listing.objects.filter(active=True)
    return render(request, "auctions/index.html", {
        "listings": listings
    })

def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")
@login_required
def create_listing(request):
    if request.method == "POST":
        title = request.POST["title"]
        description = request.POST["description"]
        starting_bid = request.POST["starting_bid"]
        image_url = request.POST.get("image_url", "")
        category = request.POST.get("category", "")

        listing = Listing(
            title=title,
            description=description,
            starting_bid=starting_bid,
            current_price=starting_bid,
            image_url=image_url,
            category=category,
            owner=request.user
        )
        listing.save()
        return HttpResponseRedirect(reverse("index"))

    return render(request, "auctions/create_listing.html")
def listing_page(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    return render(request, "auctions/listing.html", {
        "listing": listing
    })


@login_required
def toggle_watchlist(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user

    if listing in user.watchlist.all():
        user.watchlist.remove(listing)
    else:
        user.watchlist.add(listing)

    return HttpResponseRedirect(reverse("listing", args=[listing_id]))


@login_required
def watchlist_page(request):
    listings = request.user.watchlist.all()
    return render(request, "auctions/watchlist.html", {
        "listings": listings
    })


@login_required
def place_bid(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST":
        amount = Decimal(request.POST["bid_amount"])

        if amount >= listing.starting_bid and amount > listing.current_price:
            bid = Bid(listing=listing, bidder=request.user, amount=amount)
            bid.save()
            listing.current_price = amount
            listing.save()
        else:
            messages.error(request, "Your bid must be higher than the starting bid and the current price.")

    return HttpResponseRedirect(reverse("listing", args=[listing_id]))
    
    
@login_required
def close_auction(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST" and request.user == listing.owner:
        listing.active = False
        listing.save()

    return HttpResponseRedirect(reverse("listing", args=[listing_id]))
  
  
@login_required
def add_comment(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    if request.method == "POST":
        text = request.POST["text"]
        if text.strip():
            comment = Comment(listing=listing, commenter=request.user, text=text)
            comment.save()

    return HttpResponseRedirect(reverse("listing", args=[listing_id]))

def categories_page(request):
    categories = Listing.objects.filter(active=True).exclude(category="").exclude(category__isnull=True).values_list("category", flat=True).distinct()
    return render(request, "auctions/categories.html", {
        "categories": categories
    })


def category_listings(request, category_name):
    listings = Listing.objects.filter(active=True, category=category_name)
    return render(request, "auctions/category_listings.html", {
        "category_name": category_name,
        "listings": listings
    })