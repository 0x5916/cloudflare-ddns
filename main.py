import asyncio
import argparse
from datetime import datetime
from typing import List, Tuple, Any

import get_ip
from ddns import create_dns_records, edit_dns_record, list_dns_records, ip_filter
from settings import config, DDNSRecord

async def update_ip() -> None:
    print("Time:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("Fetching your public IP address...")
    
    ip_info = await get_ip.from_ipify()
    print(f"Your public IPv4 is: {ip_info.ipv4}, IPv6 is: {ip_info.ipv6}")

    print("Updating DNS records...")
    
    for zone_id, records in config.ddns_records.items():
        await update_zone_records(zone_id, records, ip_info)


async def update_zone_records(zone_id: str, records: List[DDNSRecord], ip_info) -> None:
    """Update DNS records for a specific zone."""
    print(f"\tUpdating records for zone ID: {zone_id}")
    
    cloudflare_records = await list_dns_records(zone_id)
    cloudflare_record_map = {(record.name, record.type): record for record in cloudflare_records}
    
    existing_records = []
    new_records = []
    
    for record in records:
        key = (record.name, record.type)
        if key in cloudflare_record_map:
            existing_records.append((record, cloudflare_record_map[key]))
        else:
            new_records.append(record)
    
    print(f"\tExisting records: {len(existing_records)}, New records: {len(new_records)}")
    
    # Update existing records
    await update_existing_records(zone_id, existing_records, ip_info)
    
    # Create new records
    await create_new_records(zone_id, new_records, ip_info)


async def update_existing_records(
    zone_id: str, 
    existing_records: List[Tuple[DDNSRecord, Any]], 
    ip_info
) -> None:
    for local_record, cloudflare_record in existing_records:
        current_ip = ip_filter(cloudflare_record.type, ip_info)
        
        if cloudflare_record.content == current_ip:
            print(f"\t✓ Record {local_record.name} ({local_record.type}) already has the correct IP address")
        else:
            print(f"\t↻ Updating record {local_record.name} ({local_record.type}) to new IP address...")
            await edit_dns_record(zone_id, cloudflare_record.id, local_record, current_ip)


async def create_new_records(zone_id: str, new_records: List[DDNSRecord], ip_info) -> None:
    if not new_records:
        print(f"\t✓ No new records to create for zone ID: {zone_id}")
        return
    
    print(f"\t+ Creating {len(new_records)} new record(s) for zone ID: {zone_id}")
    await create_dns_records(zone_id, new_records, ip_info)

async def main() -> None:
    parser = argparse.ArgumentParser(description='Cloudflare DDNS Updater')
    parser.add_argument('--once', action='store_true', 
                        help='Run update once and exit (default: run continuously)')
    parser.add_argument('--interval', type=int, 
                        help='Update interval in minutes (overrides config file)')
    
    args = parser.parse_args()
    
    print("Cloudflare DDNS Updater Starting...")
    print("=" * 50)
    
    if args.interval:
        update_interval = args.interval
    else:
        update_interval = config.update_interval_minutes
    
    if args.once:
        print("Mode: Single update")
        try:
            await update_ip()
            print("DNS update completed successfully!")
        except Exception as e:
            print(f"Error occurred: {e}")
            raise
    else:
        print(f"Mode: Continuous updates every {update_interval} minutes")
        print("Press Ctrl+C to stop the updater")
        print("=" * 50)

        error_count = 0
        update_count = 0

        try:
            while True:
                update_count += 1
                print(f"\n📍 Update #{update_count}")
                
                try:
                    await update_ip()
                    print("DNS update completed successfully!")
                    error_count = 0  # Reset error count on successful update
                except Exception as e:
                    error_count += 1
                    print(f"Error occurred: {e}")
                    print(f"Error count: {error_count}")
                    
                    if error_count >= 3:
                        print("Too many consecutive errors. Stopping updater.")
                        break

                print(f"Waiting {update_interval} minutes until next update...")
                print("=" * 50)
                
                # Wait for the specified interval (convert minutes to seconds)
                await asyncio.sleep(update_interval * 60)
                
        except KeyboardInterrupt:
            print("\n\nUpdater stopped by user")
            print(f"Total updates performed: {update_count}")
        except Exception as e:
            print(f"\nFatal error: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(main())
