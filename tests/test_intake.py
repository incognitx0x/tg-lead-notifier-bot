import unittest
from bot.intake import LeadIntakeManager


class TestLeadIntakeManager(unittest.TestCase):
    def test_full_intake_flow(self):
        mgr = LeadIntakeManager()
        reply1, alert1 = mgr.handle_message(101, "alex", "/start")
        self.assertIn("name", reply1.lower())
        self.assertIsNone(alert1)

        reply2, alert2 = mgr.handle_message(101, "alex", "Alex")
        self.assertIn("describe", reply2.lower())
        self.assertIsNone(alert2)

        reply3, alert3 = mgr.handle_message(101, "alex", "Price tracker script")
        self.assertIn("budget", reply3.lower())
        self.assertIsNone(alert3)

        reply4, alert4 = mgr.handle_message(101, "alex", "$30 / 2 days")
        self.assertIn("forwarded", reply4.lower())
        self.assertIsNotNone(alert4)
        self.assertIn("@alex", alert4)
        self.assertIn("Price tracker script", alert4)


if __name__ == "__main__":
    unittest.main()
