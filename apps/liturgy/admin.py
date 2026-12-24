from django.contrib import admin
from .models import (
    Evento,
    Funcao,
    OcorrenciaEvento,
)

admin.site.register(Evento)
admin.site.register(Funcao)
admin.site.register(OcorrenciaEvento)
