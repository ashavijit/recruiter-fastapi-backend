from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from recruiter.services import recruiter_service
from emailer.utils import email_sender
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def send_automated_follow_ups():
    try:
        logger.info("Starting automated follow-up process...")
        
        recruiters_due = await recruiter_service.get_recruiters_due_for_follow_up()
        
        logger.info(f"Found {len(recruiters_due)} recruiters due for follow-up")
        
        for recruiter in recruiters_due:
            try:
                success = await email_sender.send_follow_up_email(
                    to_email=recruiter.email,
                    recruiter_name=recruiter.name
                )
                
                if success:
                    await recruiter_service.update_follow_up_status(recruiter.id, recruiter.user_email)
                    
                    await recruiter_service.add_contact_log(
                        recruiter.id,
                        "automated_follow_up_sent",
                        f"Automated follow-up email sent (follow-up #{recruiter.follow_ups_sent + 1})",
                        recruiter.user_email
                    )
                    
                    logger.info(f"Automated follow-up sent to {recruiter.name} ({recruiter.email})")
                else:
                    logger.error(f"Failed to send automated follow-up to {recruiter.name} ({recruiter.email})")
                    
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
    try:
        scheduler.add_job(
            send_automated_follow_ups,
            CronTrigger(hour=9, minute=0),
            id="daily_follow_ups",
            name="Send daily follow-up emails",
            replace_existing=True
        )
        
        scheduler.start()
        logger.info("Background job scheduler started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start scheduler: {str(e)}")


def stop_scheduler():
    try:
        scheduler.shutdown()
        logger.info("Background job scheduler stopped")
    except Exception as e:
        logger.error(f"Error stopping scheduler: {str(e)}")


async def trigger_follow_ups_now():
    await send_automated_follow_ups() 