"""Allowed proposal state transitions."""

ALLOWED_TRANSITIONS = {
    ("pending", "pending"),
    ("pending", "approved"),
    ("pending", "rejected"),
    ("approved", "approved"),
    ("approved", "applied"),
    ("rejected", "rejected"),
    ("applied", "applied"),
    ("superseded", "superseded"),
    ("pending", "superseded"),
    ("approved", "superseded"),
    ("rejected", "superseded"),
    ("applied", "superseded"),
}
