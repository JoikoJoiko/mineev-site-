from django.contrib import admin
from django.utils.html import format_html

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


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('site_title', 'header_logo_text', 'start_year')

    def has_add_permission(self, request):
        if SiteSettings.objects.exists():
            return False
        return super().has_add_permission(request)


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'position', 'photo_preview')
    readonly_fields = ('photo_preview',)

    def has_add_permission(self, request):
        if TeacherProfile.objects.exists():
            return False
        return super().has_add_permission(request)

    @admin.display(description='Превью фото')
    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="width: 80px; height: 80px; object-fit: cover; border-radius: 8px;">',
                obj.photo.url
            )
        return '—'


@admin.register(WorkMediaItem)
class WorkMediaItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'media_type', 'sort', 'is_active', 'preview')
    list_editable = ('sort', 'is_active')
    list_filter = ('media_type', 'is_active')
    search_fields = ('title', 'description')
    readonly_fields = ('preview',)

    @admin.display(description='Превью')
    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 100px; height: 64px; object-fit: cover; border-radius: 8px;">',
                obj.image.url
            )

        if obj.video_file:
            return 'Видеофайл'

        if obj.video_url:
            return 'Ссылка на видео'

        return '—'


@admin.register(NewsPost)
class NewsPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'published_at', 'is_active', 'vk_post_id', 'image_preview')
    list_editable = ('is_active',)
    list_filter = ('is_active', 'published_at')
    search_fields = ('title', 'text', 'vk_post_id')
    readonly_fields = ('image_preview',)
    date_hierarchy = 'published_at'

    @admin.display(description='Изображение')
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 100px; height: 64px; object-fit: cover; border-radius: 8px;">',
                obj.image.url
            )
        return '—'


@admin.register(ScheduleFile)
class ScheduleFileAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at', 'sort', 'is_active')
    list_editable = ('sort', 'is_active')
    search_fields = ('title', 'description')
    list_filter = ('is_active',)


@admin.register(ResourceDocument)
class ResourceDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at', 'sort', 'is_active')
    list_editable = ('sort', 'is_active')
    search_fields = ('title', 'description')
    list_filter = ('is_active',)


@admin.register(SportClubBlock)
class SportClubBlockAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'vk_url')

    def has_add_permission(self, request):
        if SportClubBlock.objects.exists():
            return False
        return super().has_add_permission(request)


@admin.register(GtoStage)
class GtoStageAdmin(admin.ModelAdmin):
    list_display = ('number', 'title', 'age_group', 'sort', 'is_active')
    list_editable = ('sort', 'is_active')
    search_fields = ('title', 'age_group')
    list_filter = ('is_active',)


@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    list_display = ('phone', 'email', 'vk_url', 'ok_url')

    def has_add_permission(self, request):
        if ContactInfo.objects.exists():
            return False
        return super().has_add_permission(request)
