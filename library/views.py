from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import BookForm
from .models import Book


def login_view(request):
    if request.user.is_authenticated:
        return redirect("profile")
    form = AuthenticationForm(request, data=request.POST if request.method == "POST" else None)
    form.fields["username"].label = "Логин"
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("profile")
    return render(request, "library/login.html", {"form": form})


@login_required
def profile_view(request):
    return render(request, "library/profile.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def book_list(request):
    books = Book.objects.select_related("author").order_by("title")
    return render(request, "library/book_list.html", {"books": books})


@login_required
def book_create(request):
    form = BookForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("book_list")
    return render(request, "library/book_form.html", {"form": form})
