from unittest import TestCase

from app import assistant_service as advisor
from app.models import AssistantMessage, Look, Post


class AdvisorFollowupTests(TestCase):
    def setUp(self):
        self.rows = [
            (Post(id=i, title=name, tags=tags), Look(name=name, shape="almond", nails={}))
            for i, name, tags in [
                (1, "深红", []), (2, "奶茶", ["通勤"]), (3, "金色", []),
                (4, "派对", []), (5, "浅裸粉", ["通勤"]),
            ]
        ]
        self.history = [
            AssistantMessage(role="user", content="我想找通勤款"),
            AssistantMessage(role="assistant", cards=[{"post_id": i} for i in (1, 2, 3)]),
        ]

    def select(self, query, rows=None):
        return [post.id for post, _, _ in advisor.choose_works(
            self.rows if rows is None else rows, self.history, query
        )]

    def test_ordinal_resolves_last_card_order(self):
        self.assertEqual(self.select("第二款适合我吗"), [2])

    def test_lighter_alternative_retains_preferences(self):
        self.assertEqual(self.select("第二款挺好，有没有更淡一点的")[0], 5)

    def test_withdrawn_reference_is_not_replaced_by_unrelated_card(self):
        self.assertEqual(self.select("试戴第二款", self.rows[2:]), [])
