import sys
import os
from typing import Optional

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from db.email_sequence_repository import get_due_emails, mark_sent
from skills.cold_email.scripts.send_email import send_cold_email


async def run_due_followups(user_id: str) -> Optional[str]:
    """
    Check for and send due follow-up emails for a user.
    
    Args:
        user_id: User ID
    
    Returns:
        Summary string if emails were sent, None otherwise
    """
    print(f"🔍 Checking follow-ups for user: {user_id}")
    # Get all due emails
    due_emails = get_due_emails(user_id)
    print(f"📋 Due emails found: {len(due_emails)}")

    if not due_emails:
        return None
    
    sent_count = 0
    failed_count = 0
    sent_recipients = []
    
    for email in due_emails:
        print(f"📤 Attempting to send touch {email['touch_number']} to {email['recipient_email']}")

        email_id = email["id"]
        recipient_email = email["recipient_email"]
        subject = email["email_subject"]
        body = email["email_body"]
        touch = email["touch_number"]
        
        try:
            # Send the follow-up email
            result = send_cold_email(
                to_email=recipient_email,
                subject=subject,
                body=body,
                user_id=user_id
            )
            print(f"📨 Send result: {result}")
            
            # If successful, mark as sent
            if result and "sent" in result.lower():
                mark_sent(email_id)
                sent_count += 1
                sent_recipients.append(recipient_email)
                print(f"✅ Sent follow-up touch {touch} to {recipient_email}")
            else:
                failed_count += 1
                print(f"❌ Failed to send follow-up touch {touch} to {recipient_email}: {result}")
                
        except Exception as e:
            failed_count += 1
            print(f"❌ Error sending follow-up touch {touch} to {recipient_email}: {str(e)}")
            continue
    
    # Return summary if any emails were sent
    if sent_count > 0:
        # Remove duplicates from recipients list
        unique_recipients = list(set(sent_recipients))
        recipients_str = ", ".join(unique_recipients[:3])
        if len(unique_recipients) > 3:
            recipients_str += f" and {len(unique_recipients) - 3} more"
        
        summary = f"📬 {sent_count} follow-up email(s) sent today: {recipients_str}"
        if failed_count > 0:
            summary += f" ({failed_count} failed)"
        
        return summary
    
    return None