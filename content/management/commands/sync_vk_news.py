from django.core.management.base import BaseCommand, CommandError

from content.services.vk_news import sync_vk_news


class Command(BaseCommand):
    help = 'Import latest news posts from VK.'

    def handle(self, *args, **options):
        result = sync_vk_news()

        if not result.ok:
            raise CommandError(result.error or 'VK news sync failed.')

        self.stdout.write(
            self.style.SUCCESS(
                f'VK news sync complete: created={result.created}, deleted={result.deleted}.'
            )
        )
