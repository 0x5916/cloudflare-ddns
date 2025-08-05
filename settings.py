import json
from typing import Any, Optional

from typing import Dict, Literal

from pydantic import BaseModel

class DDNSRecord(BaseModel):
    type: Literal["A", "AAAA"]
    name: str
    ttl: Optional[int] = None
    proxied: Optional[bool] = None
    comment: Optional[str] = None
    tags: Optional[list[str]] = None


DDNSRecords = Dict[str, list[DDNSRecord]]

class Config:
    api_key: str
    update_interval_minutes: int
    ddns_records: dict[str, list[DDNSRecord]] = {}
    
    def __init__(self, config_path: str = "config.json"):
        with open(config_path, 'r') as file:
            config = json.load(file)
            self.api_key = config.get('api_key')
            ddns_records_raw = config.get('ddns_records', {})
            self.update_interval_minutes = config.get('update_interval', 10)

        # Convert raw dictionary data to Pydantic models
        for zone_id, records in ddns_records_raw.items():
            if not isinstance(zone_id, str):
                raise ValueError("Zone ID must be a string.")
            if not isinstance(records, list):
                raise ValueError(f"Records for zone ID {zone_id} must be a list.")
            
            parsed_records = []
            for record in records:
                if not isinstance(record, dict):
                    raise ValueError(f"Each record must be a dictionary for zone ID {zone_id}.")
                try:
                    parsed_records.append(DDNSRecord(**record))
                except Exception as e:
                    raise ValueError(f"Invalid record data for zone ID {zone_id}: {e}")
            
            self.ddns_records[zone_id] = parsed_records

        if self.api_key is None:
            raise ValueError("API key is required in the configuration file.")

config = Config()

if __name__ == "__main__":
    print("Configuration loaded successfully.")
    print(f"API Key: {config.api_key}")
    print(f"DDNS Records: {config.ddns_records}")