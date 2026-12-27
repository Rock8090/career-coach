"""Every number the coach relies on, in one place.

These are coaching defaults, not research findings. Change them here and the
whole engine follows.
"""

# Career areas: how much each factor counts, in percent.
FIT_WEIGHTS = {"skills": 40, "experience": 25, "education": 15, "interest": 20}
MARKET_WEIGHTS = {"demand_now": 35, "outlook": 30, "pay": 15, "entry": 20}
FIT_SHARE = 0.55
EVIDENCE_STALE_DAYS = 365

# Study hours to climb one level: 0 to 1, 1 to 2, and so on up to 5.
HOURS_PER_LEVEL = [8, 15, 25, 45, 80]
MAX_LEVEL = 5

# How each skill's hours are split between kinds of work, in order.
WORK_SPLIT = [("learn", 0.40), ("practise", 0.40), ("build", 0.20)]

SESSION_MINUTES = 60
SHORTEST_SESSION = 15
CHECKPOINT_MINUTES = 30
CHECKPOINT_EVERY = 600  # test a skill about once per this many study minutes
UNLOCK_LEVEL = 3  # a needed skill at this level no longer holds others back
REVIEW_MINUTES = 20
MOCK_MINUTES = 60
CAREER_MINUTES = 30
CAREER_MIN_DAILY = 90  # below this, a study day has no room for career tasks
RECALL_MINUTES = 10
RECALL_AFTER_DAYS = [3, 10, 24]
BUFFER = 0.10  # share of study time left free for slippage

# The last stretch before the deadline: mocks and polish, no new topics.
FINAL_SHARE = 0.15
FINAL_MIN_DAYS = 7
FINAL_MAX_DAYS = 21

# Marking an interview answer: each part scored 0 to 5.
ANSWER_WEIGHTS = {"accuracy": 35, "depth": 25, "evidence": 20, "clarity": 20}

# How far a test moves a measured level: 1.0 replaces it.
TEST_PULL = {"diagnostic": 1.0, "checkpoint": 0.7, "mock": 0.4, "mock_single": 0.2}
# After a checkpoint, untested credit may cover at most this share of what is left,
# so hours that did not raise the level cannot make a gap vanish.
CREDIT_CAP = 0.5
MIN_ITEMS = {"diagnostic": 3, "checkpoint": 2}

READINESS_WEIGHTS = {"skills": 60, "mocks": 30, "assets": 10}
CRITICAL_BOOST = 1.5
READY_SCORE = 75
READY_MOCK = 70
READY_MOCK_COUNT = 2
CRITICAL_SLACK = 0.5  # a critical skill may sit this far below target

ASSETS = {
    "cv": "CV tailored to the target role",
    "portfolio": "Portfolio or project evidence",
    "profile": "LinkedIn, GitHub or research profile",
    "stories": "Bank of interview stories",
    "applications": "Applications or referrals under way",
}

# Offers: default share of each factor, in percent. The person can change them.
OFFER_WEIGHTS = {"pay": 25, "growth": 25, "work": 20, "life": 15, "stability": 15}

JOB_STAGES = ["saved", "applied", "screen", "interview", "offer", "accepted", "rejected", "withdrawn"]
