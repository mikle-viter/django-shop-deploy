from django.shortcuts import render
from django.contrib.auth.views import LogoutView
from django.http import HttpRequest, HttpResponse
from django.urls import reverse_lazy
from django.views.generic import TemplateView


class AboutMeView(TemplateView):
    template_name = "myauth/about-me.html"


class MyLogoutView(LogoutView):
    next_page = reverse_lazy("myauth:login")


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    value = request.COOKIES.get("custom_cookie", "default_cookie_value")
    return HttpResponse(f"Cookie value: {value!r}")


def set_cookie_view(request: HttpRequest) -> HttpResponse:
    cookie_value = request.GET.get("value", "hello_cookie")
    response = HttpResponse("Cookie has been set")
    response.set_cookie("custom_cookie", cookie_value, max_age=3600)
    return response


def get_session_view(request: HttpRequest) -> HttpResponse:
    value = request.session.get("custom_session_key", "default_session_value")
    return HttpResponse(f"Session value: {value!r}")


def set_session_view(request: HttpRequest) -> HttpResponse:
    session_value = request.GET.get("value", "hello_session")
    request.session["custom_session_key"] = session_value
    return HttpResponse("Session value has been set")