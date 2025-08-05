import aiohttp
import asyncio

from attr import dataclass

@dataclass
class IPAddress:
    ipv4: str | None = None
    ipv6: str | None = None

async def from_ipify_ipv4() -> str | None:
    async with aiohttp.ClientSession() as session:
        set_timeout = aiohttp.ClientTimeout(total=1)
        try:
            async with session.get("https://api.ipify.org?format=json", timeout=set_timeout) as response:
                if response.status != 200:
                    raise aiohttp.ClientError("Failed to fetch IP address")
                data = await response.json()
                return data.get("ip")
        except (aiohttp.ClientError, asyncio.TimeoutError):
            print("Error fetching IPv4 address")
    return None

async def from_ipify_ipv6() -> str | None:
    async with aiohttp.ClientSession() as session:
        set_timeout = aiohttp.ClientTimeout(total=1)
        try:
            async with session.get("https://api6.ipify.org?format=json", timeout=set_timeout) as response:
                if response.status != 200:
                    raise aiohttp.ClientError("Failed to fetch IP address")
                data = await response.json()
                return data.get("ip")
        except (aiohttp.ClientError, asyncio.TimeoutError):
            print("Error fetching IPv6 address")
    return None

async def from_ipify() -> IPAddress:
    ipAddress = IPAddress(
        *await asyncio.gather(
            from_ipify_ipv4(),
            from_ipify_ipv6()
        )
    )
    return ipAddress

if __name__ == "__main__":
    import asyncio
    ip_info = asyncio.run(from_ipify())
    print(f"IPv4: {ip_info.ipv4}, IPv6: {ip_info.ipv6}")