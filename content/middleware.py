from django.conf import settings
from django.http import HttpResponseForbidden


class SingleAdminAccessMiddleware:
    """
    Ограничивает доступ к /admin/ только одному пользователю.

    Если ADMIN_ALLOWED_USERNAME пустой, ограничение не применяется.
    Удобно для локальной разработки.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        allowed_username = getattr(settings, 'ADMIN_ALLOWED_USERNAME', '')

        if request.path.startswith('/admin/') and allowed_username:
            if request.user.is_authenticated and request.user.username != allowed_username:
                return HttpResponseForbidden('Доступ к админке запрещён.')

        return self.get_response(request)
