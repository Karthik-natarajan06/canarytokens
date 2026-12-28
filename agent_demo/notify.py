"""Post failed tests to Slack, with the advisor's suggestion as a post."""
import os
import re
import xml.etree.ElementTree as ET
import requests

RESULTS = os.environ.get("RESULTS_PATH", "test_results.xml")
ADVICE = "advice.md"
MAX_TESTS = 10
MAX_ADVICE = 3000
MAX_NAME = 150

def short_name(name):
    if len(name) > MAX_NAME:
        return name[:MAX_NAME] + "..."
    return name


def failed_tests():
    root = ET.parse(RESULTS).getroot()
    failed = []
    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            failed.append(f"{case.get('classname')}::{case.get('name')}")
    return failed

def counts():
    suite = next(ET.parse(RESULTS).getroot().iter("testsuite"))
    return suite.get("failures"), suite.get("errors")

def slack_text(text):
    text = re.sub(r"\x1b\[[0-9;]*m", "", text).strip()
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("**", "*")
    return text

def read_advice():
    if not os.path.exists(ADVICE):
        return ""
    with open(ADVICE, encoding="utf-8", errors="replace") as f:
        text = f.read()[:MAX_ADVICE]
    text = slack_text(text)
    return text

def deliver(message):
    webhookURL = os.environ.get("SLACK_WEBHOOK_URL", "")
    if not webhookURL:
        print("no webhookURL")
        print(message)
        raise SystemExit(1)#what does raise do?
    
    try:
        response = requests.post(webhookURL, json={"text": message}, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        status = e.response.status_code if e.response is not None else "no response"
        print(f"Slack post failed ({status})")
        raise SystemExit(1)  # the alert didn't get through, so show red
    print("Sent to Slack")


def main():
    try:
        failed = failed_tests()
    except (FileNotFoundError, ET.ParseError) as e:
        run_url = os.environ.get("RUN_URL", "")
        deliver(f":warning: No usable test results, so the run may have crashed before pytest finished. Reason: {e}. Run: {run_url}")
        return

    if not failed:
        print("No failed tests, nothing to send.")
        return

    failures, errors = counts()
    lines = [f":x: {failures} failure(s) and {errors} error(s) found"]
    lines += [f"- {slack_text(short_name(name))}" for name in failed[:MAX_TESTS]]
    if len(failed) > MAX_TESTS:
        lines += [f"- and {len(failed) - MAX_TESTS} more..."]


    advice = read_advice()
    if advice:
        lines += ["", "*Suggested fix (not validated)*", advice]
    else:
        lines += ["", "No suggestion available."]
    lines += ["", os.environ.get("RUN_URL", "")]
    message="\n".join(lines)
    deliver(message)


if __name__ == "__main__":
    main()
