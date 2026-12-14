from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Create a zip archive with SQLite database and media files for deployment transfer.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            default='',
            help='Optional output zip path. Defaults to backups/deploy-bundle-YYYYmmdd-HHMMSS.zip.',
        )

    def handle(self, *args, **options):
        database = settings.DATABASES['default']

        if database['ENGINE'] != 'django.db.backends.sqlite3':
            raise CommandError('export_deploy_bundle supports only SQLite databases.')

        db_path = Path(database['NAME'])
        if not db_path.exists():
            raise CommandError(f'Database file was not found: {db_path}')

        output = options['output']
        if output:
            archive_path = Path(output)
        else:
            timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
            archive_path = settings.BASE_DIR / 'backups' / f'deploy-bundle-{timestamp}.zip'

        archive_path.parent.mkdir(parents=True, exist_ok=True)

        with ZipFile(archive_path, 'w', ZIP_DEFLATED) as archive:
            archive.write(db_path, 'db.sqlite3')

            media_root = Path(settings.MEDIA_ROOT)
            if media_root.exists():
                for file_path in media_root.rglob('*'):
                    if file_path.is_file():
                        archive.write(file_path, Path('media') / file_path.relative_to(media_root))

        self.stdout.write(self.style.SUCCESS(f'Deploy bundle created: {archive_path}'))
