from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from apps.liturgy.models import Evento, Funcao
from apps.members.models import Indisponibilidade, Membro, Pastoral, TipoMembro


class MembersModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="pastoral-owner",
            email="owner@example.com",
            password="secure-password",
        )
        self.pastoral = Pastoral.objects.create(
            nome="Música",
            usuario=self.user,
        )
        self.evento = Evento.objects.create(
            nome="Missa",
            local="Igreja",
            num_membros=2,
            pastoral=self.pastoral,
        )

    def test_pastoral_string_and_user_relationship(self):
        self.assertEqual(str(self.pastoral), "Música")
        self.assertEqual(self.user.pastorais.get(), self.pastoral)

    def test_tipo_membro_string_and_pastoral_relationship(self):
        tipo_membro = TipoMembro.objects.create(
            nome="Cantor",
            pastoral=self.pastoral,
        )

        self.assertEqual(str(tipo_membro), "Cantor")
        self.assertEqual(self.pastoral.tipos_de_membros.get(), tipo_membro)

    def test_tipo_membro_function_relationship(self):
        tipo_membro = TipoMembro.objects.create(
            nome="Cantor",
            pastoral=self.pastoral,
        )
        funcao = Funcao.objects.create(
            nome="Vocal",
            pastoral=self.pastoral,
        )
        tipo_membro.funcao.add(funcao)

        self.assertEqual(tipo_membro.funcao.get(), funcao)
        self.assertEqual(funcao.tipos_de_membros.get(), tipo_membro)

    def test_membro_defaults_optional_type_and_timestamps(self):
        membro = Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
        )

        self.assertEqual(str(membro), "Ana")
        self.assertTrue(membro.ativo)
        self.assertIsNone(membro.tipo_membro)
        self.assertIsNotNone(membro.criado_em)
        self.assertIsNotNone(membro.atualizado_em)
        self.assertEqual(self.pastoral.membros.get(), membro)

    def test_membro_can_have_a_type(self):
        tipo_membro = TipoMembro.objects.create(
            nome="Cantor",
            pastoral=self.pastoral,
        )
        membro = Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
            tipo_membro=tipo_membro,
        )

        self.assertEqual(tipo_membro.membros.get(), membro)

    def test_referenced_tipo_membro_cannot_be_deleted(self):
        tipo_membro = TipoMembro.objects.create(
            nome="Cantor",
            pastoral=self.pastoral,
        )
        Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
            tipo_membro=tipo_membro,
        )

        with self.assertRaises(ProtectedError):
            tipo_membro.delete()

    def test_indisponibilidade_string_and_membro_relationship(self):
        membro = Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
        )
        indisponibilidade = Indisponibilidade.objects.create(
            membro=membro,
            evento=self.evento,
        )

        self.assertEqual(str(indisponibilidade), "Ana - Missa")
        self.assertEqual(membro.indisponibilidades.get(), indisponibilidade)

    def test_membro_cannot_have_duplicate_indisponibilidade_for_evento(self):
        membro = Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
        )
        Indisponibilidade.objects.create(membro=membro, evento=self.evento)

        with self.assertRaises(IntegrityError):
            Indisponibilidade.objects.create(membro=membro, evento=self.evento)

    def test_deleting_pastoral_cascades_to_its_members_and_types(self):
        tipo_membro = TipoMembro.objects.create(
            nome="Cantor",
            pastoral=self.pastoral,
        )
        membro = Membro.objects.create(
            nome="Ana",
            pastoral=self.pastoral,
        )
        indisponibilidade = Indisponibilidade.objects.create(
            membro=membro,
            evento=self.evento,
        )

        self.pastoral.delete()

        self.assertFalse(TipoMembro.objects.filter(pk=tipo_membro.pk).exists())
        self.assertFalse(Membro.objects.filter(pk=membro.pk).exists())
        self.assertFalse(
            Indisponibilidade.objects.filter(pk=indisponibilidade.pk).exists()
        )
