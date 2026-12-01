"""清理验收脚本产生的临时数据（帖子/图片/草稿/会话/消息/关注）。"""

import shutil
from pathlib import Path

from app.db import SessionLocal
from app.models import Conversation, DirectMessage, Follow, Look, Post, User

MEDIA = Path(__file__).resolve().parents[1] / "media"


def main() -> None:
    db = SessionLocal()
    try:
        posts = db.query(Post).filter(Post.title.like("验收%")).all()
        removed_files = 0
        for post in posts:
            for url in (post.images or []) + ([post.cover_url] if post.cover_url else []):
                if not url:
                    continue
                name = url.rsplit("/", 1)[-1]
                for folder in MEDIA.glob("posts/*"):
                    target = folder / name
                    if target.exists():
                        target.unlink()
                        removed_files += 1
            db.query(DirectMessage).filter(DirectMessage.post_id == post.id).delete()
            db.delete(post)
        print(f"posts removed: {[p.id for p in posts]} files removed: {removed_files}")
        db.flush()

        looks = db.query(Look).filter(Look.name.like("验收%")).all()
        for look in looks:
            db.delete(look)
        print(f"looks removed: {[l.id for l in looks]}")

        mia = db.query(User).filter(User.handle == "@mia.nail").first()
        rina = db.query(User).filter(User.handle == "@rina.polish").first()
        if mia and rina:
            pair = tuple(sorted((mia.id, rina.id)))
            conv = (
                db.query(Conversation)
                .filter(Conversation.user_low_id == pair[0], Conversation.user_high_id == pair[1])
                .first()
            )
            if conv:
                db.query(DirectMessage).filter(DirectMessage.conversation_id == conv.id).delete()
                db.delete(conv)
                print(f"conversation removed: {conv.id}")
            db.query(Follow).filter(
                Follow.follower_id.in_([mia.id, rina.id]),
                Follow.following_id.in_([mia.id, rina.id]),
            ).delete(synchronize_session=False)
            print("follows between mia/rina cleared")

        db.commit()

        # 清掉空目录
        for folder in MEDIA.glob("posts/*"):
            if folder.is_dir() and not any(folder.iterdir()):
                shutil.rmtree(folder, ignore_errors=True)
    finally:
        db.close()


if __name__ == "__main__":
    main()
