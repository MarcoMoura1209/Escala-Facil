from django.urls import path
from .views import LandingTemplateView

app_name = 'core'

urlpatterns = [
    path('', LandingTemplateView.as_view(), name="landing"),
]
