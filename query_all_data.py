import sqlite3
from datetime import datetime

DB_PATH = "db.sqlite3"
PREVIEW_LIMIT = 10  # 每个表预览多少数据

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    print("==== 📦 数据库总览 ====\n")

    # 所有表名
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row["name"] for row in cur.fetchall()]
    print(f"当前数据库共有 {len(tables)} 张表：")
    for i, t in enumerate(tables, 1):
        print(f"{i}. {t}")
    print("\n")

    # 每张表结构与数据预览
    for table in tables:
        print(f"===== 🗄 表结构: {table} =====")
        cur.execute(f"PRAGMA table_info({table});")
        columns = cur.fetchall()
        for col in columns:
            print(f"  - {col['name']} ({col['type']})")
        print(f"\n--- 数据预览（最多 {PREVIEW_LIMIT} 条） ---")
        try:
            cur.execute(f"SELECT * FROM {table} LIMIT {PREVIEW_LIMIT};")
            rows = cur.fetchall()
            if rows:
                for r in rows:
                    print(dict(r))
            else:
                print("（无数据）")
        except Exception as e:
            print(f"查询失败: {e}")
        print("\n")

    # 所有用户信息
    print("===== 👤 所有用户信息及会话记录 =====")
    cur.execute("SELECT id, username, email, date_joined FROM auth_user;")
    users = cur.fetchall()
    for user in users:
        print(f"用户ID: {user['id']}, 用户名: {user['username']}, 邮箱: {user['email']}, 注册时间: {user['date_joined']}")

        # 会话
        cur.execute("""
            SELECT id, title, updated_at
            FROM chat_conversation
            WHERE user_id = ?
            ORDER BY updated_at DESC;
        """, (user["id"],))
        conversations = cur.fetchall()
        if conversations:
            for conv in conversations:
                print(f"  🗨 会话ID: {conv['id']}, 标题: {conv['title']}, 更新时间: {conv['updated_at']}")
                # 消息
                cur.execute("""
                    SELECT message_type, content, audio_url, timestamp
                    FROM chat_message
                    WHERE conversation_id = ?
                    ORDER BY timestamp ASC;
                """, (conv["id"],))
                messages = cur.fetchall()
                for msg in messages:
                    audio_info = f" 🎵 {msg['audio_url']}" if msg['audio_url'] else ""
                    print(f"    [{msg['timestamp']}] {msg['message_type']} → {msg['content']}{audio_info}")
        else:
            print("  （暂无会话）")
        print("\n")

    conn.close()
    print("✅ 数据库查询完成！")

if __name__ == "__main__":
    main()
