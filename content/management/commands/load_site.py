from pathlib import Path
from shutil import copytree

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Load a trusted site snapshot on a fresh installation.'

    def add_arguments(self, parser):
        parser.add_argument('source', nargs='?', default='/seed')

    def handle(self, *args, **options):
        source = Path(options['source'])
        media = Path(settings.MEDIA_ROOT)
        if any(m.objects.exists() for m in apps.get_app_config('content').get_models()):
            raise CommandError('Site already contains records.')
        if media.exists() and any(media.iterdir()):
            raise CommandError('Media directory is not empty.')
        fixture = source / 'content.json'
        if not fixture.is_file() or not (source / 'media').is_dir():
            raise CommandError('Expected content.json and media/.')
        copytree(source / 'media', media, dirs_exist_ok=True)
        call_command('loaddata', str(fixture.resolve()))
