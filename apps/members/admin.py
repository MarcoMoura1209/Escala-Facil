from django.contrib import admin
from .models import (
    Pastoral,
    Membro,
    TipoMembro,
    Indisponibilidade,
)

admin.site.register(Pastoral)
admin.site.register(Membro)
admin.site.register(TipoMembro)
admin.site.register(Indisponibilidade)
