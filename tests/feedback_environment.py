"""Keep synthetic tests independent of the caller's operational ledger binding."""

import os
import unittest

from feedback_ledger.operational_storage import ROOT_ENV


def isolate_feedback_environment(add_cleanup):
    """Clear only the operational selector, restoring even an empty value."""
    previous = os.environ.pop(ROOT_ENV, None)

    def restore():
        os.environ.pop(ROOT_ENV, None)
        if previous is not None:
            os.environ[ROOT_ENV] = previous

    add_cleanup(restore)


def isolate_module():
    isolate_feedback_environment(unittest.addModuleCleanup)
