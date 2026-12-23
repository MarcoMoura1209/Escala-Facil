from django.db import models


class Escala(models.Model):
    class StatusEscala(models.TextChoices):
        PENDENTE = 'pendente', 'Pendente'
        CONCLUIDO = 'concluido', 'Concluido'

    titulo = models.CharField(max_length=150)

    data_inicio = models.DateField()
    data_fim = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=StatusEscala.choices,
        default="pendente"
    )
    pastoral = models.ForeignKey(
        'members.Pastoral',
        on_delete=models.CASCADE,
        related_name='escalas'
    )

    def __str__(self):
        return self.titulo


class EscalaItem(models.Model):
    escala = models.ForeignKey(
        'Escala',
        on_delete=models.CASCADE,
        related_name='escala_item'
    )
    membro = models.ForeignKey(
        'members.Membro',
        on_delete=models.PROTECT,
        related_name='escala_item',
        null=True,
        blank=True
    )
    evento = models.ForeignKey(
        'liturgy.Evento',
        on_delete=models.PROTECT,
        related_name='escala_item',
    )
    funcao = models.ForeignKey(
        'liturgy.Funcao',
        on_delete=models.PROTECT,
        related_name='escala_item',
    )
