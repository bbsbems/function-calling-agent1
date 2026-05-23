import logging

from agent import OpenAIAgent

logger = logging.getLogger(__name__)

SEPARATOR = "=" * 50

SCENARIOS = [
    # A: Should trigger a restart (CPU is 98%)
    "The payment-server-01 is extremely slow and timing out.",
    # B: Should trigger an escalation (DB is healthy but logs might be weird)
    "Something is wrong with db-node-02",
    # C: High memory (auth-service-03) -> restart
    "Users are reporting login failures on auth-service-03.",
    # D: Dependency failure (search-index-09) -> escalate
    "Search isn't working. Can you check search-index-09?",
    # E: Healthy server (frontend-node-04) -> report healthy
    "Check frontend-node-04 just to be safe.",
]


def main(agent: OpenAIAgent) -> None:
    for prompt in SCENARIOS:
        logger.info("%s", agent.run(prompt))
        logger.info(SEPARATOR)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    agent = OpenAIAgent()
    main(agent)
