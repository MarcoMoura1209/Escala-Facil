from django.views.generic.base import TemplateView


class LandingTemplateView(TemplateView):
    template_name = 'core/landing.html'
