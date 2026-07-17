from django.db import migrations

SPORT_NAMES = ['축구', '야구', '테니스', '체조', '양궁']


def add_sports(apps, schema_editor):
    Sport = apps.get_model('classes', 'Sport')
    for name in SPORT_NAMES:
        Sport.objects.get_or_create(name=name)


def remove_sports(apps, schema_editor):
    Sport = apps.get_model('classes', 'Sport')
    Sport.objects.filter(name__in=SPORT_NAMES, classes__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('classes', '0002_class_one_line_intro'),
    ]

    operations = [
        migrations.RunPython(add_sports, remove_sports),
    ]
