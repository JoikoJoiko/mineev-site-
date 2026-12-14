from django.contrib import admin
from django.conf import settings
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.html import format_html

from .forms import TeacherProfileAdminForm
from .models import (
    ContactInfo,
    GtoStage,
    NewsPost,
    ResourceDocument,
    ScheduleFile,
    SiteSettings,
    SportClubBlock,
    TeacherProfile,
    WorkMediaItem,
)


admin.site.site_header = 'Управление сайтом преподавателя'
admin.site.site_title = 'Админка сайта'
admin.site.index_title = 'Разделы сайта'
admin.site.index_template = 'admin/content_index.html'


original_each_context = admin.site.each_context


def content_each_context(request):
    context = original_each_context(request)
    context.update({
        'github_repository_url': settings.GITHUB_REPOSITORY_URL,
        'vk_owner_id': settings.VK_OWNER_ID,
        'vk_api_version': settings.VK_API_VERSION,
        'vk_posts_count': settings.VK_POSTS_COUNT,
        'vk_news_limit': settings.VK_NEWS_LIMIT,
        'vk_log_path': 'logs/vk_news.log',
    })
    return context


admin.site.each_context = content_each_context


SECTIONS = {
    SiteSettings: 'Название сайта, шапка и подпись внизу',
    TeacherProfile: 'Имя, фотография и рассказ о себе',
    WorkMediaItem: 'Фотографии и видео для слайдера',
    NewsPost: 'Последние публикации из ВКонтакте',
    ScheduleFile: 'Файлы для скачивания по семестрам',
    ResourceDocument: 'Пособия, планы и конспекты',
    SportClubBlock: 'Свидетельство, видео и группа клуба',
    GtoStage: 'Нормативы в PDF по номерам ступеней',
    ContactInfo: 'Телефон, почта и социальные сети',
}


def ordered_app_list(request, app_label=None):
    app_list = admin.site.__class__.get_app_list(admin.site, request, app_label)

    for app in app_list:
        if app['app_label'] == 'content':
            order = list(SECTIONS)
            app['models'].sort(key=lambda row: order.index(row['model']) if row['model'] in order else len(order))
            for row in app['models']:
                model = row['model']
                row['hint'] = SECTIONS.get(model, '')
                if model in (SiteSettings, TeacherProfile, SportClubBlock, ContactInfo):
                    obj = model.objects.only('pk').first()
                    if obj and row['admin_url']:
                        row['direct'] = reverse(f'admin:content_{model._meta.model_name}_change', args=[obj.pk])

    return app_list


admin.site.get_app_list = ordered_app_list


class HumanAdminMixin:
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == 'is_active':
            kwargs['label'] = 'Показывать на сайте'
        if db_field.name == 'sort':
            kwargs.update(label='Порядок', help_text='Меньшее число показывается раньше. Можно оставить как есть.')
        if db_field.name == 'media_type':
            kwargs['label'] = 'Что добавить'
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    class Media:
        css = {
            'all': ('css/admin_human.css',),
        }


class SingleItemAdminMixin(HumanAdminMixin):
    def has_add_permission(self, request):
        if self.model.objects.exists():
            return False
        return super().has_add_permission(request)


@admin.register(SiteSettings)
class SiteSettingsAdmin(SingleItemAdminMixin, admin.ModelAdmin):
    list_display = ('site_title', 'header_logo_text', 'start_year')
    fieldsets = (
        ('Общее оформление сайта', {
            'description': 'Эти настройки видны в заголовке браузера, шапке и подвале сайта.',
            'fields': ('site_title', 'header_logo_text', 'footer_text', 'start_year'),
        }),
    )


@admin.register(TeacherProfile)
class TeacherProfileAdmin(SingleItemAdminMixin, admin.ModelAdmin):
    form = TeacherProfileAdminForm
    list_display = ('full_name', 'position', 'photo_preview')
    readonly_fields = ('photo_preview', 'hero_photo_hint')
    fieldsets = (
        ('Главный экран сайта', {
            'description': 'Это первое, что посетитель видит на сайте: фото, имя, должность и короткое описание.',
            'fields': ('full_name', 'position', 'description'),
        }),
        ('Фотография на главной', {
            'description': 'После загрузки фото сдвиньте и увеличьте его так, чтобы важная часть попала в вертикальную рамку.',
            'fields': ('photo', 'photo_crop_data', 'hero_photo_hint', 'photo_preview'),
        }),
    )

    @admin.display(description='Как фото будет выглядеть')
    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" class="admin-preview admin-preview--hero" alt="">',
                obj.photo.url,
            )
        return 'Фото пока не загружено'

    @admin.display(description='Ориентир для кадрирования')
    def hero_photo_hint(self, obj):
        return mark_safe(
            '<div class="admin-help-card">'
            '<strong>Рамка повторяет пропорции фотографии на главном экране.</strong>'
            '<span>После сохранения на сайте останется только выбранная часть фото.</span>'
            '</div>'
        )


@admin.register(WorkMediaItem)
class WorkMediaItemAdmin(HumanAdminMixin, admin.ModelAdmin):
    list_display = ('title', 'media_type', 'sort', 'is_active', 'preview')
    list_editable = ('sort', 'is_active')
    list_filter = ('media_type', 'is_active')
    search_fields = ('title', 'description')
    readonly_fields = ('preview',)
    fieldsets = (
        ('Раздел “О моей работе”', {
            'description': 'Добавьте фото или видео. На сайте материалы показываются в этом же порядке сортировки.',
            'fields': ('title', 'description', 'media_type', 'is_active', 'sort'),
        }),
        ('Файл или ссылка', {
            'description': 'Заполните только то поле, которое соответствует выбранному типу материала.',
            'fields': ('image', 'video_file', 'video_url', 'preview'),
        }),
    )

    @admin.display(description='Предпросмотр')
    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" class="admin-preview" alt="">',
                obj.image.url,
            )

        if obj.video_file:
            return 'Загружен видеофайл'

        if obj.video_url:
            return 'Указана ссылка на видео'

        return 'Материал еще не заполнен'


@admin.register(NewsPost)
class NewsPostAdmin(HumanAdminMixin, admin.ModelAdmin):
    def has_change_permission(self, request, obj=None):
        return False

    list_display = ('title', 'published_at', 'vk_post_id', 'image_preview')
    list_filter = ('is_active', 'published_at')
    search_fields = ('title', 'text', 'vk_post_id')
    readonly_fields = ('title', 'text', 'published_at', 'image', 'image_preview', 'vk_post_id', 'source_url', 'attachments')
    date_hierarchy = 'published_at'
    fieldsets = (
        ('Новости из VK', {
            'description': 'Новости загружаются автоматически из VK. Ручное добавление больше не используется.',
            'fields': ('title', 'text', 'published_at', 'image', 'image_preview', 'attachments'),
        }),
        ('Источник VK', {
            'fields': ('vk_post_id', 'source_url'),
            'classes': ('collapse',),
        }),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description='Изображение')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" class="admin-preview" alt="">',
                obj.image.url,
            )
        return 'Изображение не добавлено'


@admin.register(ScheduleFile)
class ScheduleFileAdmin(HumanAdminMixin, admin.ModelAdmin):
    list_display = ('title', 'uploaded_at', 'sort', 'is_active')
    list_editable = ('sort', 'is_active')
    search_fields = ('title', 'description')
    list_filter = ('is_active',)
    fieldsets = (
        ('Раздел “Расписание занятий”', {
            'description': 'Загрузите файл расписания и задайте понятное название для кнопки скачивания.',
            'fields': ('title', 'description', 'file', 'is_active', 'sort'),
        }),
    )


@admin.register(ResourceDocument)
class ResourceDocumentAdmin(HumanAdminMixin, admin.ModelAdmin):
    list_display = ('title', 'uploaded_at', 'sort', 'is_active')
    list_editable = ('sort', 'is_active')
    search_fields = ('title', 'description')
    list_filter = ('is_active',)
    fieldsets = (
        ('Раздел “Ресурсы и документы”', {
            'description': 'Методические материалы, документы и другие файлы для скачивания.',
            'fields': ('title', 'description', 'file', 'is_active', 'sort'),
        }),
    )


@admin.register(SportClubBlock)
class SportClubBlockAdmin(SingleItemAdminMixin, admin.ModelAdmin):
    list_display = ('title', 'is_active', 'vk_url')
    fieldsets = (
        ('Раздел “ССК ПРОФИ”', {
            'description': 'Текст, ссылка на группу и видео спортивного клуба.',
            'fields': ('title', 'description', 'vk_url', 'certificate', 'video_file', 'video_url', 'is_active'),
        }),
    )


@admin.register(GtoStage)
class GtoStageAdmin(HumanAdminMixin, admin.ModelAdmin):
    list_display = ('number', 'title', 'sort', 'is_active')
    list_editable = ('sort', 'is_active')
    search_fields = ('title',)
    list_filter = ('is_active',)
    fieldsets = (
        ('Раздел “Нормы ВСК ГТО”', {
            'description': 'Добавьте номер ступени, название и PDF-файл с нормативами.',
            'fields': ('number', 'title', 'file', 'is_active', 'sort'),
        }),
    )


@admin.register(ContactInfo)
class ContactInfoAdmin(SingleItemAdminMixin, admin.ModelAdmin):
    list_display = ('phone', 'email', 'vk_url', 'ok_url')
    fieldsets = (
        ('Подвал сайта: контакты', {
            'description': 'Эти данные выводятся в самом низу сайта.',
            'fields': ('phone', 'email', 'vk_url', 'ok_url', 'extra_text'),
        }),
    )
