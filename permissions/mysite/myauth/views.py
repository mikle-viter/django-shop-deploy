from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LogoutView
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import TemplateView

from .models import Profile


class AboutMeView(TemplateView):
    template_name = "myauth/about-me.html"


class MyLogoutView(LogoutView):
    next_page = reverse_lazy("myauth:login")


class RegisterView(View):
    template_name = "myauth/register.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        form = UserCreationForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            return redirect("myauth:about-me")
        return render(request, self.template_name, {"form": form})