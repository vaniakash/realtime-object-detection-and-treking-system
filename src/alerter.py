"""
src/alerter.py
Email alert system for the Real-Time Object Detection and Tracking System.
Sends Gmail SMTP alerts for crowd threshold and intruder events.
Uses a cooldown mechanism to prevent alert spam.
"""

import smtplib
import threading
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# ── SMTP Configuration ────────────────────────────────────────────────────────
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "eromify.in@gmail.com"
SMTP_PASS = "dsts vlia twof cimq"
ALERT_TO   = "eromify.in@gmail.com"   # Recipient — change as needed

# ── Alert Thresholds ───────────────────────────────────────────────────────────
CROWD_THRESHOLD   = 5          # Alert when active tracks exceed this
COOLDOWN_SECONDS  = 60         # Minimum gap between same-type alerts (seconds)

# ── Internal State ─────────────────────────────────────────────────────────────
_last_alert_time: dict[str, float] = {}
_lock = threading.Lock()


def _can_send(alert_type: str) -> bool:
    """Returns True if cooldown has elapsed for this alert type."""
    with _lock:
        last = _last_alert_time.get(alert_type, 0)
        if time.time() - last >= COOLDOWN_SECONDS:
            _last_alert_time[alert_type] = time.time()
            return True
        return False


def _send_email(subject: str, body: str) -> None:
    """Internal: compose and send an HTML email via Gmail SMTP."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"Detection System <{SMTP_USER}>"
        msg["To"]      = ALERT_TO

        now_str = datetime.now().strftime("%d %b %Y, %I:%M:%S %p")

        html = f"""
        <html><body style="font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:24px;">
          <div style="max-width:560px;margin:auto;background:#1e293b;border-radius:12px;
                      padding:28px;border:1px solid #334155;">
            <h2 style="color:#f59e0b;margin:0 0 8px">⚠️ {subject}</h2>
            <p style="color:#94a3b8;font-size:13px;margin:0 0 20px">{now_str}</p>
            <div style="background:#0f172a;border-radius:8px;padding:16px;
                        font-size:15px;line-height:1.7;color:#cbd5e1;">
              {body}
            </div>
            <p style="margin-top:24px;font-size:12px;color:#475569;">
              — Real-Time Object Detection &amp; Tracking System
            </p>
          </div>
        </body></html>
        """
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, ALERT_TO, msg.as_string())

        print(f"[Alerter] ✅ Email sent: {subject}")

    except Exception as e:
        print(f"[Alerter] ❌ Failed to send email: {e}")


def send_async(subject: str, body: str) -> None:
    """Fire-and-forget: send email in a background thread (non-blocking)."""
    threading.Thread(target=_send_email, args=(subject, body), daemon=True).start()


# ── Public Alert Functions ────────────────────────────────────────────────────

def alert_crowd(track_count: int) -> None:
    """
    Send an alert when the number of simultaneously tracked objects
    exceeds CROWD_THRESHOLD.
    """
    if track_count > CROWD_THRESHOLD and _can_send("crowd"):
        subject = f"🚨 Crowd Alert — {track_count} Objects Detected"
        body = (
            f"The system detected <strong>{track_count} active objects</strong> "
            f"simultaneously in the monitored area.<br><br>"
            f"This exceeds the configured crowd threshold of "
            f"<strong>{CROWD_THRESHOLD} objects</strong>.<br><br>"
            f"Please review the live dashboard immediately."
        )
        send_async(subject, body)


def alert_entry(track_id: int, class_name: str, total_entries: int) -> None:
    """
    Send an alert on every 10th cumulative entry crossing.
    Prevents per-event spam while still providing periodic updates.
    """
    if total_entries > 0 and total_entries % 10 == 0 and _can_send("entry"):
        subject = f"📥 Entry Milestone — {total_entries} Total Entries"
        body = (
            f"The entry counter has reached <strong>{total_entries} crossings</strong>.<br><br>"
            f"Latest entry: <strong>{class_name}</strong> (Track ID: {track_id}).<br><br>"
            f"Check the dashboard for real-time telemetry."
        )
        send_async(subject, body)


def alert_exit(track_id: int, class_name: str, total_exits: int) -> None:
    """
    Send an alert on every 10th cumulative exit crossing.
    """
    if total_exits > 0 and total_exits % 10 == 0 and _can_send("exit"):
        subject = f"📤 Exit Milestone — {total_exits} Total Exits"
        body = (
            f"The exit counter has reached <strong>{total_exits} crossings</strong>.<br><br>"
            f"Latest exit: <strong>{class_name}</strong> (Track ID: {track_id}).<br><br>"
            f"Check the dashboard for real-time telemetry."
        )
        send_async(subject, body)


def alert_unknown_person(track_id: int) -> None:
    """
    Alert when an UNKNOWN (unregistered) person is detected in the frame.
    Uses a per-track cooldown so the same unknown person doesn't spam emails.
    """
    alert_key = f"unknown_{track_id}"
    if _can_send(alert_key):
        subject = "🚨 Unknown Person Detected!"
        body = (
            f"An <strong>unrecognized person</strong> has been detected in the monitored area.<br><br>"
            f"Track ID: <strong>#{track_id}</strong><br>"
            f"Time: <strong>{datetime.now().strftime('%d %b %Y, %I:%M:%S %p')}</strong><br><br>"
            f"This person is <strong>not in your face registry</strong>. "
            f"Please review the live dashboard immediately.<br><br>"
            f"<a href='http://localhost:8000' style='color:#6366f1'>Open Dashboard →</a>"
        )
        send_async(subject, body)


def alert_repeat_visitor(name: str, visit_count: int) -> None:
    """
    Send an alert when a named person is detected for the Nth time.
    Triggered at 3rd visit, 5th visit, and every 5th visit thereafter.
    """
    if visit_count < 3:
        return
    if visit_count != 3 and visit_count % 5 != 0:
        return
    if _can_send(f"repeat_{name}"):
        subject = f"🔁 Repeat Visitor Alert — {name} (Visit #{visit_count})"
        body = (
            f"<strong>{name}</strong> has been detected for the "
            f"<strong>{visit_count}{'rd' if visit_count==3 else 'th'} time</strong> "
            f"in the monitored area.<br><br>"
            f"This person has been seen repeatedly. Please review the dashboard and "
            f"assess if any action is required.<br><br>"
            f"<em>First seen at: logged in database. Current time: "
            f"{datetime.now().strftime('%d %b %Y, %I:%M %p')}</em>"
        )
        send_async(subject, body)


def alert_object_in_hand(person_name: str, track_id: int, object_class: str) -> None:
    """
    Alert when a person is detected holding/carrying a notable or dangerous object.
    Dangerous: knife, scissors, baseball bat, gun (if custom trained)
    Notable: backpack, handbag, suitcase, laptop, cell phone, bottle
    """
    DANGEROUS = {"knife", "scissors", "baseball bat"}
    NOTABLE   = {"backpack", "handbag", "suitcase", "laptop", "cell phone", "bottle", "umbrella"}

    obj_lower = object_class.lower()
    is_dangerous = obj_lower in DANGEROUS
    is_notable   = obj_lower in NOTABLE

    if not (is_dangerous or is_notable):
        return

    alert_key = f"object_{track_id}_{obj_lower}"
    if not _can_send(alert_key):
        return

    if is_dangerous:
        emoji   = "⚠️🔪"
        urgency = "URGENT — Potentially dangerous object detected!"
        color   = "#ef4444"
    else:
        emoji   = "🎒"
        urgency = "Notable object detected on a person."
        color   = "#f59e0b"

    label = person_name if person_name else f"Track ID #{track_id}"
    subject = f"{emoji} Object Alert — {label} carrying {object_class}"
    body = (
        f"<span style='color:{color};font-weight:bold'>{urgency}</span><br><br>"
        f"Person: <strong>{label}</strong><br>"
        f"Object detected: <strong>{object_class}</strong><br>"
        f"Time: {datetime.now().strftime('%d %b %Y, %I:%M:%S %p')}<br><br>"
        f"Please review the live camera feed immediately."
    )
    send_async(subject, body)


def alert_system_start() -> None:
    """Send a startup notification email when the server boots."""
    if _can_send("startup"):
        subject = "🟢 Detection System Started"
        body = (
            "The Real-Time Object Detection &amp; Tracking System has started successfully.<br><br>"
            "The live dashboard is now accessible at "
            "<a href='http://localhost:8000' style='color:#6366f1'>http://localhost:8000</a>.<br><br>"
            f"Model: <strong>YOLOv8s</strong> | Device: <strong>MPS (Apple GPU)</strong>"
        )
        send_async(subject, body)
