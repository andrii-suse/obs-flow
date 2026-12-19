import os
import sys
from django.core.management.base import BaseCommand
from accounts.models import SSHKey


class Command(BaseCommand):
    help = "Look up and format authorized SSH public keys for OpenSSH AuthorizedKeysCommand."

    def add_arguments(self, parser):
        parser.add_argument("--user", type=str, default=None, help="Filter by username.")
        parser.add_argument("--fingerprint", type=str, default=None, help="Filter by key fingerprint.")
        parser.add_argument(
            "--manage-path",
            type=str,
            default=None,
            help="Path to manage.py or wrapper executable (defaults to absolute path of current script).",
        )

    def handle(self, *args, **options):
        qs = SSHKey.objects.select_related("user").filter(user__is_active=True)

        user_filter = options.get("user")
        if user_filter:
            qs = qs.filter(user__username__iexact=user_filter)

        fp_filter = options.get("fingerprint")
        if fp_filter:
            qs = qs.filter(fingerprint=fp_filter)

        manage_path = options.get("manage_path")
        python_bin = sys.executable or "python3"
        if manage_path:
            if manage_path.endswith(".py"):
                cmd_prefix = f"{python_bin} {manage_path}"
            else:
                cmd_prefix = manage_path
        else:
            cmd_prefix = f"{python_bin} {os.path.abspath(sys.argv[0])}"

        for key in qs:
            self.stdout.write(
                f'command="{cmd_prefix} git_shell {key.user.username} --key-id {key.id}",'
                f'no-port-forwarding,no-X11-forwarding,no-agent-forwarding,no-pty {key.public_key.strip()}'
            )
