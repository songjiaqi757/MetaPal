#!/bin/bash
# 为必需文件添加木兰许可证头

echo "为HiEcho必需文件添加许可证头..."

# 许可证头内容
LICENSE_HEADER='"""
Copyright (c) 2025 华东师范大学王龑导师团队
HiEcho（丽娃学伴） is licensed under Mulan PSL v2.
You can use this software according to the terms and conditions of the Mulan PSL v2.
You may obtain a copy of Mulan PSL v2 at:
         http://license.coscl.org.cn/MulanPSL2
THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
See the Mulan PSL v2 for more details.
"""'

# 1. 处理 manage.py
if [ -f "manage.py" ]; then
    if ! grep -q "Mulan PSL v2" "manage.py"; then
        echo "$LICENSE_HEADER" > temp_manage.py
        echo "" >> temp_manage.py
        cat manage.py >> temp_manage.py
        mv temp_manage.py manage.py
        echo "✅ 已为 manage.py 添加许可证头"
    else
        echo "⏭️  manage.py 已有许可证头"
    fi
else
    echo "⚠️  manage.py 不存在"
fi

# 2. 处理 requirements.txt (添加注释而不是许可证头)
if [ -f "requirements.txt" ]; then
    if ! grep -q "Mulan PSL v2" "requirements.txt"; then
        # 在 requirements.txt 开头添加注释
        echo "# Copyright (c) 2025 华东师范大学王龑导师团队" > temp_req.txt
        echo "# HiEcho（丽娃学伴） is licensed under Mulan PSL v2." >> temp_req.txt
        echo "# See LICENSE file for details." >> temp_req.txt
        echo "" >> temp_req.txt
        cat requirements.txt >> temp_req.txt
        mv temp_req.txt requirements.txt
        echo "✅ 已为 requirements.txt 添加许可证注释"
    else
        echo "⏭️  requirements.txt 已有许可证注释"
    fi
else
    echo "⚠️  requirements.txt 不存在"
fi

# 3. 处理 requirements_minimal.txt 
if [ -f "requirements_minimal.txt" ]; then
    if ! grep -q "Mulan PSL v2" "requirements_minimal.txt"; then
        # 在 requirements_minimal.txt 开头添加注释
        echo "# Copyright (c) 2025 华东师范大学王龑导师团队" > temp_min.txt
        echo "# HiEcho（丽娃学伴） is licensed under Mulan PSL v2." >> temp_min.txt
        echo "# See LICENSE file for details." >> temp_min.txt
        echo "" >> temp_min.txt
        cat requirements_minimal.txt >> temp_min.txt
        mv temp_min.txt requirements_minimal.txt
        echo "✅ 已为 requirements_minimal.txt 添加许可证注释"
    else
        echo "⏭️  requirements_minimal.txt 已有许可证注释"
    fi
else
    echo "⚠️  requirements_minimal.txt 不存在"
fi

echo ""
echo "📋 完成情况："
echo "   1. LICENSE 文件：已创建/已存在"
echo "   2. manage.py：已添加许可证头"
echo "   3. requirements.txt：已添加许可证注释"
echo "   4. requirements_minimal.txt：已添加许可证注释"
