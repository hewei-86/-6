"""按帖子 id 清理测试数据（帖子 + 图片文件 + 未被引用的关联 look）。"""

import sys
from pathlib import Path

from app.db import SessionLocal
from app.models import DirectMessage, Look, Post

MEDIA = Path(__file__).resolve().parents[1] / "media"


def main(ids: list[int]) -> None:
    db = SessionLocal()
    removed_files = 0
    try:
        for post_id in ids:
            post = db.get(Post, post_id)
            if not post:
                print(f"post {post_id} 不存在")
                continue
            urls = list(post.images or [])
            if post.cover_url and post.cover_url not in urls:
                urls.append(post.cover_url)
            # 先删帖子再判断文件是否还被别的帖子引用，避免误删共享图片
            db.query(DirectMessage).filter(DirectMessage.post_id == post.id).delete()
            db.delete(post)
            db.flush()
            for url in urls:
                still_used = any(
                    url in (other.images or []) or other.cover_url == url
                    for other in db.query(Post).all()
                )
                if still_used:
                    print(f"跳过仍被引用的图片 {url.rsplit('/', 1)[-1]}")
                    continue
                name = url.rsplit("/", 1)[-1]
                for folder in MEDIA.glob("posts/*"):
                    target = folder / name
                    if target.exists():
                        target.unlink()
                        removed_files += 1
            look_id = post.look_id
            look = db.get(Look, look_id)
            if look and not db.query(Post).filter(Post.look_id == look_id).count():
                db.delete(look)
                print(f"look {look_id} 一并删除（已无引用）")
            print(f"post {post_id} 已删除")
        db.commit()
        print(f"图片文件删除 {removed_files} 个")
    finally:
        db.close()


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]])
