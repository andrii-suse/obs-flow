import os
import sys
from django.core.management.base import BaseCommand
from git_transport.ssh import handle_ssh_command


class Command(BaseCommand):
    help = "Execute git transport commands (git-upload-pack, git-receive-pack) in an SSH session."

    def add_arguments(self, parser):
        parser.add_argument("username", type=str, help="Username of the connecting user.")
        parser.add_argument(
            "--key-id",
            type=int,
            default=None,
            help="Optional database ID of the SSH key used for authentication.",
        )
        parser.add_argument(
            "-c",
            "--command",
            type=str,
            default=None,
            help="Original SSH command. If not passed, SSH_ORIGINAL_COMMAND environment variable is used.",
        )

    def handle(self, *args, **options):
        username = options["username"]
        key_id = options.get("key_id")
        command_str = options["command"] or os.environ.get("SSH_ORIGINAL_COMMAND", "")

        if not command_str:
            self.stderr.write("OBS Flow SSH Error: No command provided.\n")
            sys.exit(1)

        from accounts.models import User
        try:
            user = User.objects.get(username__iexact=username)
            if not user.is_active:
                self.stderr.write(f"OBS Flow SSH Error: User '{username}' is inactive.\n")
                sys.exit(1)
        except User.DoesNotExist:
            self.stderr.write(f"OBS Flow SSH Error: User '{username}' does not exist.\n")
            sys.exit(1)

        ssh_key = None
        if key_id is not None:
            from accounts.models import SSHKey
            try:
                ssh_key = SSHKey.objects.select_related("user").get(id=key_id)
                if ssh_key.user_id != user.id:
                    self.stderr.write(f"OBS Flow SSH Error: SSH key #{key_id} does not belong to user '{username}'.\n")
                    sys.exit(1)
            except SSHKey.DoesNotExist:
                self.stderr.write(f"OBS Flow SSH Error: SSH key #{key_id} does not exist.\n")
                sys.exit(1)

        ret = handle_ssh_command(
            username=user,
            command_str=command_str,
            stdin=sys.stdin.buffer,
            stdout=sys.stdout.buffer,
            stderr=self.stderr,
            ssh_key=ssh_key,
        )
        sys.exit(ret)
