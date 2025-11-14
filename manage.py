#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys

# 🌍 公网地址自动打印（CloudStudio）
forwarded_host = os.environ.get("HTTP_X_FORWARDED_HOST")
if forwarded_host:
    print(f"\n🌍 公网访问地址: https://{forwarded_host}\n")
else:
    print("\n⚠️ 启动后请在 CloudStudio 右上角 [端口] 面板查看公网 URL")
def main():
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hiecho.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
