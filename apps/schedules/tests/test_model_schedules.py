from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.liturgy.models import Evento, Funcao
from apps.members.models import Membro, Pastoral
from apps.schedules.models import Escala, EscalaItem


class SchedulesModelTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="schedule-owner",
            email="schedule@example.com",
            password="secure-password",
        )
        self.pastoral = Pastoral.objects.create(
            nome="Música",
            usuario=user,
        )
        self.escala = Escala.objects.create(
            titulo="Escala de domingo",
            data_inicio=date(2026, 12, 20),
            data_fim=date(2026, 12, 20),
            pastoral=self.pastoral,
        )
        self.evento = Evento.objects.create(
            nome="Missa",
            local="Igreja",
            num_membros=1,
            pastoral=self.pastoral,
        )
        self.funcao = Funcao.objects.create(
            nome="Vocal",
            pastoral=self.pastoral,
        )
        self.membro = Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
        )

    def test_escala_string_default_status_and_pastoral_relationship(self):
        self.assertEqual(str(self.escala), "Escala de domingo")
        self.assertEqual(self.escala.status, Escala.StatusEscala.PENDENTE)
        self.assertEqual(self.pastoral.escalas.get(), self.escala)

    def test_escala_item_relationships_and_optional_member(self):
        item = EscalaItem.objects.create(
            escala=self.escala,
            membro=self.membro,
            evento=self.evento,
            funcao=self.funcao,
        )
        item_without_member = EscalaItem.objects.create(
            escala=self.escala,
            evento=self.evento,
            funcao=self.funcao,
        )

        self.assertEqual(item.escala, self.escala)
        self.assertEqual(item.membro, self.membro)
        self.assertEqual(item.evento, self.evento)
        self.assertEqual(item.funcao, self.funcao)
        self.assertEqual(self.escala.escala_item.count(), 2)
        self.assertEqual(self.membro.escala_item.get(), item)
        self.assertIsNone(item_without_member.membro)

    def test_deleting_escala_cascades_to_items(self):
        item = EscalaItem.objects.create(
            escala=self.escala,
            evento=self.evento,
            funcao=self.funcao,
        )

        self.escala.delete()

        self.assertFalse(EscalaItem.objects.filter(pk=item.pk).exists())
