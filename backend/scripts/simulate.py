"""
Email ingestion simulator.

Replays email-data-advanced.json against the live API at a configurable rate.

Usage:
    python simulate.py --file ../../email-data-advanced.json --speed 1
    python simulate.py --thread thread_bob_outage --speed 10
"""

import asyncio
import argparse
import json
import httpx
from datetime import datetime
from typing import List, Dict


async def send_email(email: Dict, api_url: str = "http://localhost:8000"):
    """Send single email to ingestion endpoint."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{api_url}/api/ingest",
                json={
                    "message_id": email["message_id"],
                    "sender": email["sender"],
                    "subject": email["subject"],
                    "body": email["body"],
                    "timestamp": email["timestamp"],
                    "thread_id": email["thread_id"]
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                status_symbol = "✓" if result["status"] == "queued" else "⟳"
                print(f"{status_symbol} [{email['message_id']}] {email['sender']}: {email['subject'][:50]}")
                return result
            else:
                print(f"✗ Error {response.status_code}: {email['message_id']}")
                return None
        except Exception as e:
            print(f"✗ Exception: {email['message_id']} - {str(e)}")
            return None


async def simulate_emails(
    emails: List[Dict],
    speed: int = 1,
    api_url: str = "http://localhost:8000"
):
    """
    Simulate email ingestion.
    
    Args:
        emails: List of email dictionaries
        speed: Emails per second
        api_url: API base URL
    """
    print(f"\n{'='*70}")
    print(f"Email Ingestion Simulation")
    print(f"{'='*70}")
    print(f"Total emails: {len(emails)}")
    print(f"Speed: {speed} emails/second")
    print(f"API: {api_url}")
    print(f"{'='*70}\n")
    
    delay = 1.0 / speed
    
    # Send emails
    for i, email in enumerate(emails, 1):
        # Introduce deliberate duplicates every 10th email to test idempotency
        if i % 10 == 0:
            print(f"\n[Duplicate test] Re-sending email {i-1}...")
            await send_email(emails[i-2], api_url)
        
        await send_email(email, api_url)
        
        # Progress indicator
        if i % 10 == 0:
            print(f"\nProgress: {i}/{len(emails)} ({i*100//len(emails)}%)\n")
        
        await asyncio.sleep(delay)
    
    print(f"\n{'='*70}")
    print(f"Simulation complete: {len(emails)} emails sent")
    print(f"{'='*70}\n")


async def main():
    parser = argparse.ArgumentParser(description="Simulate email ingestion")
    parser.add_argument(
        "--file",
        type=str,
        default="../../email-data-advanced.json",
        help="Path to email data JSON file"
    )
    parser.add_argument(
        "--speed",
        type=int,
        default=1,
        help="Emails per second (default: 1, load test: 10)"
    )
    parser.add_argument(
        "--thread",
        type=str,
        default=None,
        help="Only replay specific thread_id"
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default="http://localhost:8000",
        help="API base URL"
    )
    
    args = parser.parse_args()
    
    # Load emails
    try:
        with open(args.file, 'r', encoding='utf-8') as f:
            emails = json.load(f)
    except FileNotFoundError:
        print(f"Error: File {args.file} not found")
        return
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {args.file}")
        return
    
    # Filter by thread if specified
    if args.thread:
        emails = [e for e in emails if e["thread_id"] == args.thread]
        if not emails:
            print(f"Error: No emails found for thread_id '{args.thread}'")
            return
    
    # Sort by timestamp to maintain thread order
    emails.sort(key=lambda x: x["timestamp"])
    
    # Run simulation
    await simulate_emails(emails, speed=args.speed, api_url=args.api_url)


if __name__ == "__main__":
    asyncio.run(main())
