from kafka import KafkaProducer
from kafka import KafkaProducer
from faker import Faker
import json
import time

fake = Faker()

producer = KafkaProducer(
    bootstrap_servers="kafka-demo-godwinekele19-e023.c.aivencloud.com:14910",
    security_protocol="SSL",
    ssl_cafile=r"C:\Users\IN\Desktop\devops-practice\ca.pem",
    ssl_certfile=r"C:\Users\IN\Desktop\devops-practice\service.cert",
    ssl_keyfile=r"C:\Users\IN\Desktop\devops-practice\service.key",
    api_version=(3, 5, 0),
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

print("Streaming fake data to Kafka... Press Ctrl+C to stop")

try:
    while True:
        message = {
            "id": fake.uuid4(),
            "name": fake.name(),
            "email": fake.email(),
            "address": fake.address(),
            "created_at": fake.iso8601()
        }

        producer.send("test-topic", value=message)
        print("Sent:", message)
        time.sleep(2)

except KeyboardInterrupt:
    print("\nStopping producer gracefully...")

finally:
    producer.flush()
    producer.close()
    print("Producer closed cleanly")
