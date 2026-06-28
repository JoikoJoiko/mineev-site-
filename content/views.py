from datetime import date

from django.shortcuts import render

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
from .services.vk_news import sync_vk_news_if_needed


def home(request):
    sync_vk_news_if_needed()

    site_settings = SiteSettings.objects.first()
    teacher = TeacherProfile.objects.first()
    club = SportClubBlock.objects.filter(is_active=True).first()
    contacts = ContactInfo.objects.first()
    gto_stages = GtoStage.objects.filter(is_active=True)

    context = {
        'site_settings': site_settings,
        'teacher': teacher,
        'work_media': WorkMediaItem.objects.filter(is_active=True),
        'news_posts': NewsPost.objects.filter(is_active=True).exclude(vk_post_id='')[:5],
        'schedule_files': ScheduleFile.objects.filter(is_active=True),
        'resource_documents': ResourceDocument.objects.filter(is_active=True),
        'club': club,
        'gto_stages': gto_stages,
        'first_gto_stage': gto_stages.first(),
        'contacts': contacts,
        'current_year': date.today().year,
    }

    return render(request, 'home.html', context)
