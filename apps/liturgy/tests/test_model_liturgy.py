from datetime import date, time

from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from apps.liturgy.models import Evento, Funcao, OcorrenciaEvento
from apps.members.models import Pastoral
from apps.schedules.models import Escala


class LiturgyModelTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="liturgy-owner",
            email="liturgy@example.com",
            password="secure-password",
        )
        self.pastoral = Pastoral.objects.create(
            nome="Música",
            usuario=user,
        )
        self.funcao = Funcao.objects.create(
            nome="Vocal",
            pastoral=self.pastoral,
        )
        self.evento = Evento.objects.create(
            nome="Missa",
            local="Igreja",
            num_membros=2,
            pastoral=self.pastoral,
        )
        self.escala = Escala.objects.create(
            titulo="Escala de domingo",
            data_inicio=date(2026, 12, 20),
            data_fim=date(2026, 12, 20),
            pastoral=self.pastoral,
        )

    def test_funcao_string_and_pastoral_relationship(self):
        self.assertEqual(str(self.funcao), "Vocal")
        self.assertEqual(self.pastoral.funcoes.get(), self.funcao)

    def test_evento_defaults_and_function_relationship(self):
        self.evento.funcao.add(self.funcao)

        self.assertEqual(str(self.evento), "Missa")
        self.assertTrue(self.evento.ativo)
        self.assertEqual(self.pastoral.eventos.get(), self.evento)
        self.assertEqual(self.funcao.eventos.get(), self.evento)

    def test_ocorrencia_string_and_relationships(self):
        ocorrencia = OcorrenciaEvento.objects.create(
            evento=self.evento,
            escala=self.escala,
            data=date(2026, 12, 20),
            horario=time(10, 30),
        )

        self.assertEqual(str(ocorrencia), "Missa - 2026-12-20 às 10:30:00")
        self.assertEqual(self.evento.ocorrencias.get(), ocorrencia)
        self.assertEqual(self.escala.ocorrencias.get(), ocorrencia)

    def test_event_with_occurrence_cannot_be_deleted(self):
        OcorrenciaEvento.objects.create(
            evento=self.evento,
            escala=self.escala,
            data=date(2026, 12, 20),
            horario=time(10, 30),
        )

        with self.assertRaises(ProtectedError):
            self.evento.delete()

    def test_deleting_schedule_cascades_to_occurrences(self):
        ocorrencia = OcorrenciaEvento.objects.create(
            evento=self.evento,
            escala=self.escala,
            data=date(2026, 12, 20),
            horario=time(10, 30),
        )

        self.escala.delete()

        self.assertFalse(OcorrenciaEvento.objects.filter(pk=ocorrencia.pk).exists())
