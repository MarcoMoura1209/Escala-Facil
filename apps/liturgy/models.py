from django.db import models


class Funcao(models.Model):
    nome = models.CharField(max_length=50)
    pastoral = models.ForeignKey(
        'members.Pastoral',
        on_delete=models.PROTECT,
        related_name='funcoes',
    )

    class Meta:
        verbose_name = 'Funcao'
        verbose_name_plural = 'Funcoes'

    def __str__(self):
        return self.nome


class Evento(models.Model):
    nome = models.CharField(max_length=100)
    local = models.CharField(max_length=100)
    num_membros = models.PositiveIntegerField()
    pastoral = models.ForeignKey(
        'members.Pastoral',
        on_delete=models.CASCADE,
        related_name='eventos'
    )
    funcao = models.ManyToManyField(
        'Funcao',
        related_name='eventos',
    )
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class OcorrenciaEvento(models.Model):
    evento = models.ForeignKey(
        'Evento',
        on_delete=models.PROTECT,
        related_name="ocorrencias"
    )

    escala = models.ForeignKey(
        'schedules.Escala',
        on_delete=models.CASCADE,
        related_name="ocorrencias"
    )

    data = models.DateField()
    horario = models.TimeField()

    def __str__(self):
        return f"{self.evento.nome} - {self.data} às {self.horario}"
