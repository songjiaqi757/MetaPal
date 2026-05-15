"""
Copyright (c) 2025 华东师范大学王龑导师团队
MetaPal（丽娃学伴） is licensed under Mulan PSL v2.
You can use this software according to the terms and conditions of the Mulan PSL v2.
You may obtain a copy of Mulan PSL v2 at:
         http://license.coscl.org.cn/MulanPSL2
THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
See the Mulan PSL v2 for more details.
"""

#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys

# 🌍 公网地址自动打印（CloudStudio）
forwarded_host = os.environ.get("HTTP_X_FORWARDED_HOST")
if forwarded_host:
    try:
        print(f"\n🌍 公网访问地址: https://{forwarded_host}\n")
    except UnicodeEncodeError:
        print(f"\nPublic URL: https://{forwarded_host}\n")
else:
    try:
        print("\n⚠️ 启动后请在 CloudStudio 右上角 [端口] 面板查看公网 URL")
    except UnicodeEncodeError:
        print("\nPlease check the public URL in CloudStudio port panel")


def main():
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "MetaPal.settings")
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
