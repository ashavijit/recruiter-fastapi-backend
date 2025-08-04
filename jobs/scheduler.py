from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from recruiter.services import RecruiterService
from emailer.utils import email_sender
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize scheduler and services
scheduler = AsyncIOScheduler()
recruiter_service = RecruiterService()


async def send_automated_follow_ups():
    """Send automated follow-up emails to recruiters who are due for follow-up."""
    try:
        logger.info("Starting automated follow-up process...")
        
        # Get recruiters due for follow-up
        recruiters_due = await recruiter_service.get_recruiters_due_for_follow_up()
        
        logger.info(f"Found {len(recruiters_due)} recruiters due for follow-up")
        
        for recruiter in recruiters_due:
            try:
                # Send follow-up email
                success = await email_sender.send_follow_up_email(
                    to_email=recruiter.email,
                    recruiter_name=recruiter.name
                )
                
                if success:
                    # Update follow-up status
                    await recruiter_service.update_follow_up_status(recruiter.id, recruiter.user_email)
                    
                    # Log the automated follow-up
                    await recruiter_service.add_contact_log(
                        recruiter.id,
                        "automated_follow_up_sent",
                        f"Automated follow-up email sent (follow-up #{recruiter.follow_ups_sent + 1})",
                        recruiter.user_email
                    )
                    
                    logger.info(f"Automated follow-up sent to {recruiter.name} ({recruiter.email})")
                else:
                    logger.error(f"Failed to send automated follow-up to {recruiter.name} ({recruiter.email})")
                    
                    # Log the failed attempt
                    await recruiter_service.add_contact_log(
                        recruiter.id,
                        "automated_follow_up_failed",
                        "Automated follow-up email failed to send",
                        recruiter.user_email
                    )
            
            except Exception as e:
                logger.error(f"Error processing follow-up for {recruiter.name}: {str(e)}")
        
        logger.info("Automated follow-up process completed")
    
    except Exception as e:
        logger.error(f"Error in automated follow-up process: {str(e)}")


def start_scheduler():
    """Start the background job scheduler."""
    try:
        # Schedule daily follow-up job at 9:00 AM
        scheduler.add_job(
            send_automated_follow_ups,
            CronTrigger(hour=9, minute=0),
            id="daily_follow_ups",
            name="Send daily follow-up emails",
            replace_existing=True
        )
        
        # Start the scheduler
        scheduler.start()
        logger.info("Background job scheduler started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start scheduler: {str(e)}")


def stop_scheduler():
    """Stop the background job scheduler."""
    try:
        scheduler.shutdown()
        logger.info("Background job scheduler stopped")
    except Exception as e:
        logger.error(f"Error stopping scheduler: {str(e)}")


# Manual trigger function for testing
async def trigger_follow_ups_now():
    """Manually trigger follow-up emails (for testing purposes)."""
    await send_automated_follow_ups() 