from get_ip import IPAddress
from settings import DDNSRecord, config
from cloudflare import NOT_GIVEN, AsyncCloudflare

client = AsyncCloudflare(api_token=config.api_key)

async def list_dns_records(zone_id):
    response = await client.dns.records.list(zone_id=zone_id)
    return response.result

def ip_filter(type: str, ip_address: IPAddress) -> str:
    ip_content = None
    if type == "A":
        ip_content = ip_address.ipv4
    elif type == "AAAA":
        ip_content = ip_address.ipv6
    else:
        raise ValueError(f"Unsupported record type: {type}")
    if ip_content is None:
        raise ValueError(f"IP address for type {type} is not available.")
    return ip_content

async def create_dns_records(zone_id: str, records: list[DDNSRecord], ip_address: IPAddress) -> list:
    results = []

    for record in records:
        try:
            ip_content: str = ip_filter(record.type, ip_address)
        except ValueError as e:
            print(f"Skipping record {record.name} ({record.type}): {e}")
            continue
        response = await client.dns.records.create(
            zone_id=zone_id, type=record.type, name=record.name,
            content=ip_content, proxied=record.proxied if record.proxied is not None else NOT_GIVEN, 
            comment=record.comment if record.comment is not None else NOT_GIVEN,
            tags=record.tags if record.tags is not None else NOT_GIVEN, 
            ttl=record.ttl if record.ttl is not None else NOT_GIVEN
        )
        results.append(response)
    return results

async def edit_dns_record(zone_id: str, record_id: str, record: DDNSRecord, ip: str):
    response = await client.dns.records.edit(
        zone_id=zone_id, dns_record_id=record_id, type=record.type, name=record.name,
        content=ip, proxied=record.proxied if record.proxied is not None else NOT_GIVEN,
        comment=record.comment if record.comment is not None else NOT_GIVEN, 
        tags=record.tags if record.tags is not None else NOT_GIVEN,
        ttl=record.ttl if record.ttl is not None else NOT_GIVEN
    )
    return response

if __name__ == "__main__":
    import asyncio

    async def test_list_dns_records():
        for zone_id, _ in config.ddns_records.items():
            print(f"Listing DNS records for zone ID: {zone_id}")
            records = await list_dns_records(zone_id)
            print("DNS Records:", records)

    async def test_create_dns_records():
        for zone_id, records in config.ddns_records.items():
            print(f"Creating DNS records for zone ID: {zone_id}")
            ip_address = IPAddress(None, "2001:4860:4860::8888")  # Example IP address
            result = await create_dns_records(zone_id, records, ip_address)
            print(result)

    asyncio.run(test_list_dns_records())
    asyncio.run(test_create_dns_records())