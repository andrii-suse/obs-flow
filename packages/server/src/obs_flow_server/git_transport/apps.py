from django.apps import AppConfig


class GitTransportConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "git_transport"

    def ready(self):
        import sys
        # Only start the server when running the HTTP/bolt server or running tests
        if any(cmd in sys.argv for cmd in ("runbolt", "runserver", "test")):
            from .hook_server import start_hook_server
            try:
                start_hook_server()
            except Exception:
                pass
