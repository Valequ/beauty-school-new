"""
Views для сертификатов.

Сейчас одна публичная ручка: скачать свой сертификат по id. Проверяем
права — только владелец UserCourse или админ. Ссылка на файл в MEDIA
тоже работает (через django.views.static в debug), но отдельный view
защищает от угадывания URL и не зависит от настроек раздачи media.
"""

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from .models import Certificate


@login_required
def download(request, certificate_id):
    cert = get_object_or_404(Certificate.objects.select_related('user_course'), pk=certificate_id)

    user = request.user
    is_owner = cert.user_course.user_id == user.id
    is_admin = user.is_superuser or user.is_staff or getattr(user, 'role', '') == 'admin'
    if not (is_owner or is_admin):
        raise Http404

    if not cert.pdf_file:
        raise Http404

    response = FileResponse(cert.pdf_file.open('rb'), as_attachment=True,
                            filename=f'{cert.number}.pdf')
    return response
