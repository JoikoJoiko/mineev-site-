from pathlib import Path

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


MAX_IMAGE_SIZE_MB = 5
MAX_DOCUMENT_SIZE_MB = 20
MAX_VIDEO_SIZE_MB = 100


def validate_file_size(file, max_size_mb):
    if file.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f'Размер файла не должен превышать {max_size_mb} МБ.')


def validate_image_size(file):
    validate_file_size(file, MAX_IMAGE_SIZE_MB)


def validate_document_size(file):
    validate_file_size(file, MAX_DOCUMENT_SIZE_MB)


def validate_video_size(file):
    validate_file_size(file, MAX_VIDEO_SIZE_MB)


def validate_file_extension(file, allowed_extensions):
    extension = Path(file.name).suffix.lower().replace('.', '')

    if extension not in allowed_extensions:
        raise ValidationError(
            f'Недопустимый формат файла. Разрешены: {", ".join(allowed_extensions)}.'
        )


def validate_image_extension(file):
    validate_file_extension(file, ['jpg', 'jpeg', 'png', 'webp'])


def validate_document_extension(file):
    validate_file_extension(file, ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx'])


def validate_video_extension(file):
    validate_file_extension(file, ['mp4', 'webm', 'mov'])


class ActiveOrderedModel(models.Model):
    is_active = models.BooleanField('Активно', default=True)
    sort = models.PositiveIntegerField('Сортировка', default=500)

    class Meta:
        abstract = True
        ordering = ['sort', 'id']


class SiteSettings(models.Model):
    site_title = models.CharField('Название сайта', max_length=255, default='Сайт преподавателя')
    header_logo_text = models.CharField('Текст логотипа в шапке', max_length=100, default='home')
    footer_text = models.CharField('Текст в подвале', max_length=255, default='Сайт преподавателя')
    start_year = models.PositiveIntegerField('Год начала', default=2025)

    vk_group_id = models.CharField(
        'ID или короткое имя группы ВК',
        max_length=255,
        blank=True,
        help_text='Например: club123456789 или screen_name группы. Пригодится для синхронизации новостей.'
    )

    class Meta:
        verbose_name = 'Настройки сайта'
        verbose_name_plural = 'Настройки сайта'

    def __str__(self):
        return self.site_title


class TeacherProfile(models.Model):
    full_name = models.CharField('ФИО', max_length=255)
    position = models.CharField('Должность', max_length=255, blank=True)
    photo = models.ImageField(
        'Фото',
        upload_to='teacher/',
        blank=True,
        null=True,
        validators=[validate_image_size, validate_image_extension],
    )
    description = models.TextField('Описание')

    class Meta:
        verbose_name = 'Профиль преподавателя'
        verbose_name_plural = 'Профиль преподавателя'

    def __str__(self):
        return self.full_name


class WorkMediaItem(ActiveOrderedModel):
    MEDIA_TYPE_IMAGE = 'image'
    MEDIA_TYPE_VIDEO_FILE = 'video_file'
    MEDIA_TYPE_VIDEO_URL = 'video_url'

    MEDIA_TYPE_CHOICES = [
        (MEDIA_TYPE_IMAGE, 'Фото'),
        (MEDIA_TYPE_VIDEO_FILE, 'Видеофайл'),
        (MEDIA_TYPE_VIDEO_URL, 'Ссылка на видео'),
    ]

    title = models.CharField('Заголовок', max_length=255)
    description = models.TextField('Описание', blank=True)
    media_type = models.CharField('Тип медиа', max_length=20, choices=MEDIA_TYPE_CHOICES)

    image = models.ImageField(
        'Фото',
        upload_to='work/images/',
        blank=True,
        null=True,
        validators=[validate_image_size, validate_image_extension],
    )
    video_file = models.FileField(
        'Видеофайл',
        upload_to='work/videos/',
        blank=True,
        null=True,
        validators=[validate_video_size, validate_video_extension],
    )
    video_url = models.URLField('Ссылка на видео', blank=True)

    class Meta:
        verbose_name = 'Медиа о работе'
        verbose_name_plural = 'О моей работе: фото и видео'
        ordering = ['sort', 'id']

    def clean(self):
        if self.media_type == self.MEDIA_TYPE_IMAGE and not self.image:
            raise ValidationError('Для типа "Фото" нужно загрузить изображение.')

        if self.media_type == self.MEDIA_TYPE_VIDEO_FILE and not self.video_file:
            raise ValidationError('Для типа "Видеофайл" нужно загрузить видео.')

        if self.media_type == self.MEDIA_TYPE_VIDEO_URL and not self.video_url:
            raise ValidationError('Для типа "Ссылка на видео" нужно указать ссылку.')

    def __str__(self):
        return self.title


class NewsPost(ActiveOrderedModel):
    title = models.CharField('Заголовок', max_length=255)
    text = models.TextField('Текст новости')
    published_at = models.DateTimeField('Дата публикации', default=timezone.now)
    attachments = models.JSONField('Вложения VK', default=list, blank=True)

    image = models.ImageField(
        'Изображение',
        upload_to='news/',
        blank=True,
        null=True,
        validators=[validate_image_size, validate_image_extension],
    )

    vk_post_id = models.CharField('ID поста ВК', max_length=100, blank=True, db_index=True)
    source_url = models.URLField('Ссылка на источник', blank=True)

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ['-published_at', 'sort', 'id']

    def __str__(self):
        return self.title


class ScheduleFile(ActiveOrderedModel):
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)

    file = models.FileField(
        'Файл расписания',
        upload_to='schedule/',
        validators=[validate_document_size],
    )

    uploaded_at = models.DateTimeField('Дата загрузки', auto_now_add=True)

    class Meta:
        verbose_name = 'Файл расписания'
        verbose_name_plural = 'Расписание занятий'
        ordering = ['sort', 'id']

    @property
    def file_extension(self):
        return Path(self.file.name).suffix.replace('.', '').upper()

    def __str__(self):
        return self.title

class ResourceDocument(ActiveOrderedModel):
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)

    file = models.FileField(
        'Файл',
        upload_to='documents/',
        validators=[validate_document_size],
    )

    uploaded_at = models.DateTimeField('Дата загрузки', auto_now_add=True)

    class Meta:
        verbose_name = 'Документ'
        verbose_name_plural = 'Ресурсы и документы'
        ordering = ['sort', 'id']

    def __str__(self):
        return self.title


class SportClubBlock(models.Model):
    certificate = models.ImageField(
        'Свидетельство клуба', upload_to='club/certificates/', blank=True,
        validators=[validate_image_size, validate_image_extension],
    )
    title = models.CharField('Заголовок', max_length=255, default='ССК “ПРОФИ”')
    description = models.TextField('Описание', blank=True)
    vk_url = models.URLField('Ссылка на группу ВК', blank=True)

    video_file = models.FileField(
        'Видеофайл',
        upload_to='club/videos/',
        blank=True,
        null=True,
        validators=[validate_video_size, validate_video_extension],
    )
    video_url = models.URLField('Ссылка на видео', blank=True)

    is_active = models.BooleanField('Активно', default=True)

    class Meta:
        verbose_name = 'ССК ПРОФИ'
        verbose_name_plural = 'ССК ПРОФИ'

    def __str__(self):
        return self.title


class GtoStage(ActiveOrderedModel):
    number = models.PositiveIntegerField('Номер ступени')
    title = models.CharField('Название', max_length=255, blank=True)
    age_group = models.CharField('Возрастная группа', max_length=255, blank=True)

    file = models.FileField(
        'Файл с нормами',
        upload_to='gto/',
        validators=[validate_document_size],
    )

    class Meta:
        verbose_name = 'Ступень ГТО'
        verbose_name_plural = 'Нормы ВСК ГТО'
        ordering = ['number', 'sort', 'id']

    def __str__(self):
        if self.title:
            return f'{self.number} ступень — {self.title}'
        return f'{self.number} ступень'


class ContactInfo(models.Model):
    phone = models.CharField('Телефон', max_length=50, blank=True)
    email = models.EmailField('Email', blank=True)
    vk_url = models.URLField('ВКонтакте', blank=True)
    ok_url = models.URLField('Одноклассники', blank=True)
    extra_text = models.TextField('Дополнительный текст', blank=True)

    class Meta:
        verbose_name = 'Контактная информация'
        verbose_name_plural = 'Контактная информация'

    def __str__(self):
        return 'Контактная информация'
