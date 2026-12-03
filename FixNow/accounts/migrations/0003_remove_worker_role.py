from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_alter_customuser_id'),
    ]

    operations = [
        migrations.AlterField(
            model_name='customuser',
            name='role',
            field=models.CharField(
                choices=[
                    ('STUDENT', 'Student'),
                    ('ADMIN_1', 'Admin 1'),
                    ('ADMIN_2', 'Admin 2'),
                ],
                default='STUDENT',
                max_length=20,
            ),
        ),
    ]
