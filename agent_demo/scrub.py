# Removes webhook URLs from test results, so a leaked secret never reaches the AI model or Slack.
# It only catches the patterns listed below.
# why/how
import os
import re
import sys

PATTERNS = [
    (r"https://hooks\.slack\.com/services/[\w/-]+", "[SLACK WEBHOOK REMOVED]"),
    (r"https://discord\.com/api/webhooks/[\w/-]+", "[DISCORD WEBHOOK REMOVED]"),
    (r"https://chat\.googleapis\.com/v1/spaces/[^\s\"'<>\]]+", "[GOOGLE CHAT WEBHOOK REMOVED]"),
    (r"https://[\w.-]+\.powerplatform\.com[^\s\"'<>\]]+", "[TEAMS WEBHOOK REMOVED]"),
]


def scrub(text):
    for pattern, label in PATTERNS:
        text = re.sub(pattern, label, text)
    return text


if __name__ == "__main__":
    for path in sys.argv[1:]:
        if not os.path.exists(path):
            print("Not found, skipping", path)
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(scrub(text))
        print("Scrubbed", path)