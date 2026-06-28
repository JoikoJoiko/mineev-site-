import base64
import binascii
from pathlib import Path

from django import forms
from django.core.files.base import ContentFile

from .models import TeacherProfile


class TeacherProfileAdminForm(forms.ModelForm):
    photo_crop_data = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = TeacherProfile
        fields = '__all__'

    class Media:
        css = {
            'all': ('css/admin_human.css',),
        }
        js = ('js/admin_teacher_crop.js',)

    def clean_photo_crop_data(self):
        crop_data = self.cleaned_data.get('photo_crop_data', '')

        if not crop_data:
            return ''

        if not crop_data.startswith('data:image/'):
            raise forms.ValidationError('Не удалось подготовить обрезанную фотографию. Попробуйте загрузить фото еще раз.')

        return crop_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        crop_data = self.cleaned_data.get('photo_crop_data')

        if crop_data:
            try:
                header, encoded = crop_data.split(',', 1)
                extension = 'png' if 'image/png' in header else 'jpg'
                image_bytes = base64.b64decode(encoded)
            except (ValueError, binascii.Error):
                raise forms.ValidationError('Не удалось сохранить обрезанную фотографию. Попробуйте загрузить фото еще раз.')

            original_name = Path(instance.photo.name or 'teacher-photo.jpg').stem
            instance.photo.save(
                f'{original_name}-hero.{extension}',
                ContentFile(image_bytes),
                save=False,
            )

        if commit:
            instance.save()
            self.save_m2m()

        return instance
