"""Seed configuración global de reglas de descuento."""
import json
import os
import sys
import time

from kafka import KafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")

CONFIG = {
    "config_key": "global",
    "min_discount_pct": 10,
    "max_discount_pct": 95,
    "max_launch_discount_pct": 40,
    "cooldown_days": 30,
    "min_duration_days": 1,
    "max_duration_days": 14,
    "price_floor": 1.99,
    "block_price_change_when_active": True,
    "require_approval_all": True,
    "auto_approve_below_pct": 0,
}


def main() -> int:
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP.split(","),
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        key_serializer=lambda k: k.encode("utf-8") if k else None,
    )
    now = int(time.time() * 1000)
    payload = {**CONFIG, "updated_by": "system", "updated_at": now, "deleted": False}
    producer.send("fact_discount_config", key="global", value=payload)
    producer.flush()
    producer.close()
    print("OK: configuración global de descuentos sembrada")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)
