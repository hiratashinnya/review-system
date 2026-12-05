"""Regression for the test-only operational environment boundary."""

import os
import unittest
from unittest.mock import patch

from feedback_ledger.operational_storage import ROOT_ENV
from tests.feedback_environment import isolate_feedback_environment
from tests.unit.feedback_external_fixture import ExternalCliFixture


class FeedbackEnvironmentTests(unittest.TestCase):
    def test_cleanup_restores_only_the_selector(self):
        with patch.dict(os.environ):
            for value in (None, "", "/synthetic/operational"):
                with self.subTest(value=value):
                    os.environ.pop(ROOT_ENV, None)
                    if value is not None:
                        os.environ[ROOT_ENV] = value
                    cleanups = []
                    isolate_feedback_environment(cleanups.append)
                    self.assertNotIn(ROOT_ENV, os.environ)
                    os.environ[ROOT_ENV] = "/synthetic/test"
                    os.environ["FEEDBACK_TEST_SENTINEL"] = "unrelated"
                    cleanups.pop()()
                    self.assertEqual(os.environ.get(ROOT_ENV), value)
                    self.assertEqual(os.environ["FEEDBACK_TEST_SENTINEL"], "unrelated")

    def test_fixture_ignores_inherited_selector_and_restores_it(self):
        with patch.dict(os.environ, {ROOT_ENV: "/synthetic/not-a-real-checkout"}):
            fixture = ExternalCliFixture()
            try:
                fixture.setUp()
                self.assertNotIn(ROOT_ENV, os.environ)
                fixture.seed_entry()
                self.assertIn("total=1", fixture.cli("status", "--now", "2026-09-19"))
                self.assertIn("total=0", fixture.cli("status", "--now", "2026-09-19", external=False))
            finally:
                fixture.doCleanups()
            self.assertEqual(os.environ[ROOT_ENV], "/synthetic/not-a-real-checkout")
