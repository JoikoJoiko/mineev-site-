import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests
from django.conf import settings
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.utils import timezone

from content.models import NewsPost


logger = logging.getLogger(__name__)

VK_WALL_GET_URL = 'https://api.vk.com/method/wall.get'
SYNC_CACHE_KEY = 'content:vk_news:last_sync_attempt'
ERROR_CACHE_SECONDS = 5 * 60


@dataclass
class VkNewsSyncResult:
    ok: bool
    created: int = 0
    deleted: int = 0
    error: str = ''


def sync_vk_news_if_needed():
    if cache.get(SYNC_CACHE_KEY):
        return VkNewsSyncResult(ok=True)

    try:
        result = sync_vk_news()
    except Exception as exc:
        logger.exception('Unexpected VK news sync failure: %s', exc)
        result = VkNewsSyncResult(ok=False, error=str(exc))

    cache_timeout = settings.VK_NEWS_SYNC_INTERVAL_SECONDS if result.ok else ERROR_CACHE_SECONDS
    cache.set(SYNC_CACHE_KEY, timezone.now().isoformat(), cache_timeout)

    return result


def sync_vk_news():
    if not settings.VK_SERVICE_TOKEN:
        logger.warning('VK news sync skipped: VK_SERVICE_TOKEN is not configured.')
        return VkNewsSyncResult(ok=False, error='VK_SERVICE_TOKEN is not configured.')

    try:
        response = requests.get(
            VK_WALL_GET_URL,
            params={
                'owner_id': settings.VK_OWNER_ID,
                'count': settings.VK_POSTS_COUNT,
                'filter': 'owner',
                'access_token': settings.VK_SERVICE_TOKEN,
                'v': settings.VK_API_VERSION,
            },
            timeout=12,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        logger.error('VK wall.get failed: %s', type(exc).__name__)
        return VkNewsSyncResult(ok=False, error='VK wall.get request failed.')
    except ValueError as exc:
        logger.exception('VK news sync failed: VK returned invalid JSON: %s', exc)
        return VkNewsSyncResult(ok=False, error='VK returned invalid JSON.')

    if 'error' in payload:
        error = payload['error']
        logger.error(
            'VK news sync failed: error_code=%s error_msg=%s',
            error.get('error_code'),
            error.get('error_msg'),
        )
        return VkNewsSyncResult(ok=False, error=error.get('error_msg', 'VK API error.'))

    items = payload.get('response', {}).get('items', [])
    if not isinstance(items, list):
        logger.error('VK news sync failed: response.items is missing or invalid.')
        return VkNewsSyncResult(ok=False, error='response.items is missing or invalid.')

    latest_items = items[:settings.VK_NEWS_LIMIT]
    latest_external_ids = [_external_id(item) for item in latest_items if _external_id(item)]
    created = 0

    for item in latest_items:
        external_id = _external_id(item)
        if not external_id:
            continue

        if NewsPost.objects.filter(vk_post_id=external_id).exists():
            continue

        content_post = _content_post(item)
        post = NewsPost.objects.create(
            title=_title_from_text(content_post.get('text', '')),
            text=content_post.get('text', ''),
            published_at=datetime.fromtimestamp(item.get('date', 0), tz=timezone.get_current_timezone()),
            vk_post_id=external_id,
            source_url=f'https://vk.com/wall{external_id}',
            is_active=True,
            sort=500,
            attachments=_normalize_attachments(content_post.get('attachments', [])),
        )
        _save_first_photo(post, content_post.get('attachments', []), external_id)
        created += 1

    delete_queryset = NewsPost.objects.exclude(vk_post_id='').exclude(vk_post_id__in=latest_external_ids)
    deleted, _ = delete_queryset.delete()

    return VkNewsSyncResult(ok=True, created=created, deleted=deleted)


def _external_id(item):
    owner_id = item.get('owner_id')
    post_id = item.get('id')

    if owner_id is None or post_id is None:
        return ''

    return f'{owner_id}_{post_id}'


def _content_post(item):
    copy_history = item.get('copy_history') or []

    if copy_history:
        return copy_history[0]

    return item


def _title_from_text(text):
    clean_text = ' '.join((text or '').split())

    if not clean_text:
        return 'Новость VK'

    return clean_text[:80]


def _normalize_attachments(attachments):
    normalized = []

    for attachment in attachments or []:
        attachment_type = attachment.get('type')

        if attachment_type == 'photo':
            photo_url = _largest_photo_url(attachment.get('photo', {}))
            if photo_url:
                normalized.append({'type': 'photo', 'url': photo_url})
            continue

        if attachment_type == 'link':
            link = attachment.get('link', {})
            normalized.append({
                'type': 'link',
                'url': link.get('url', ''),
                'title': link.get('title', ''),
            })
            continue

        if attachment_type == 'video':
            video = attachment.get('video', {})
            owner_id = video.get('owner_id')
            video_id = video.get('id')
            normalized.append({
                'type': 'video',
                'title': video.get('title', 'Видео'),
                'url': f'https://vk.com/video{owner_id}_{video_id}' if owner_id and video_id else '',
            })
            continue

        if attachment_type == 'doc':
            doc = attachment.get('doc', {})
            normalized.append({
                'type': 'doc',
                'title': doc.get('title', 'Документ'),
                'url': doc.get('url', ''),
            })

    return normalized


def _largest_photo_url(photo):
    sizes = photo.get('sizes') or []

    if not sizes:
        return ''

    largest = max(sizes, key=lambda size: size.get('width', 0) * size.get('height', 0))
    return largest.get('url', '')


def _save_first_photo(post, attachments, external_id):
    for attachment in attachments or []:
        if attachment.get('type') != 'photo':
            continue

        photo_url = _largest_photo_url(attachment.get('photo', {}))
        if not photo_url:
            continue

        try:
            response = requests.get(photo_url, timeout=12)
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.warning('VK news sync could not download photo for %s: %s', external_id, exc)
            return

        extension = Path(urlparse(photo_url).path).suffix or '.jpg'
        safe_external_id = external_id.replace('-', 'm').replace('_', '-')
        post.image.save(
            f'vk-{safe_external_id}{extension}',
            ContentFile(response.content),
            save=True,
        )
        return
