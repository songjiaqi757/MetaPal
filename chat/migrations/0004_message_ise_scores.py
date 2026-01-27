# Generated migration for ISE evaluation scores

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('chat', '0003_message_audio_duration'),
    ]

    operations = [
        migrations.AddField(
            model_name='message',
            name='ise_total_score',
            field=models.FloatField(blank=True, null=True, verbose_name='ISE总评分'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_accuracy_score',
            field=models.FloatField(blank=True, null=True, verbose_name='准确度'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_fluency_score',
            field=models.FloatField(blank=True, null=True, verbose_name='流利度'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_integrity_score',
            field=models.FloatField(blank=True, null=True, verbose_name='完整度'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_emotion_score',
            field=models.FloatField(blank=True, null=True, verbose_name='情感分数'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_phone_score',
            field=models.FloatField(blank=True, null=True, verbose_name='音素分数'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_tone_score',
            field=models.FloatField(blank=True, null=True, verbose_name='声调分数'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_audio_duration',
            field=models.IntegerField(blank=True, null=True, verbose_name='音频时长(ms)'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_is_rejected',
            field=models.BooleanField(default=False, verbose_name='是否被拒绝'),
        ),
        migrations.AddField(
            model_name='message',
            name='ise_result_xml',
            field=models.TextField(blank=True, null=True, verbose_name='完整XML结果'),
        ),
    ]
