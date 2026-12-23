from django.db import migrations, models
import django.db.models.deletion


def ensure_all_indisponibilidades_have_event(apps, schema_editor):
    indisponibilidade = apps.get_model('members', 'Indisponibilidade')
    if indisponibilidade.objects.filter(evento__isnull=True).exists():
        raise RuntimeError(
            'Assign an event to every existing Indisponibilidade before '
            'applying this migration.'
        )


class Migration(migrations.Migration):

    dependencies = [
        ('members', '0002_indisponibilidade_evento_tipomembro_funcao_and_more'),
    ]

    operations = [
        migrations.RunPython(
            ensure_all_indisponibilidades_have_event,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name='indisponibilidade',
            name='evento',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='indisponibilidades',
                to='liturgy.evento',
            ),
        ),
    ]
