from django.conf import settings
from django.db import models


class Pastoral(models.Model):
    nome = models.CharField(max_length=100)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pastorais'
    )

    class Meta:
        verbose_name = 'Pastoral'
        verbose_name_plural = 'Pastorais'

    def __str__(self):
        return self.nome


class TipoMembro(models.Model):
    nome = models.CharField(max_length=50)
    pastoral = models.ForeignKey(
        'members.Pastoral',
        on_delete=models.CASCADE,
        related_name='tipos_de_membros',
    )
    funcao = models.ManyToManyField(
        'liturgy.Funcao',
        related_name='tipos_de_membros',
    )

    def __str__(self):
        return self.nome


class Membro(models.Model):
    nome = models.CharField(max_length=50)
    pastoral = models.ForeignKey(
        'members.Pastoral',
        on_delete=models.CASCADE,
        related_name='membros'
    )
    tipo_membro = models.ForeignKey(
        'TipoMembro',
        on_delete=models.PROTECT,
        related_name='membros',
        null=True,
        blank=True,
    )

    ativo = models.BooleanField(default=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome


class Indisponibilidade(models.Model):
    membro = models.ForeignKey(
        'Membro',
        on_delete=models.CASCADE,
        related_name='indisponibilidades'
    )
    evento = models.ForeignKey(
        'liturgy.Evento',
        on_delete=models.CASCADE,
        related_name='indisponibilidades',
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['membro', 'evento'],
                name='unique_indisponibilidade_membro_evento'
            )
        ]

    def __str__(self):
        return f'{self.membro} - {self.evento}'
