from faker import Faker

fake = Faker()

message = {
    "name": fake.name(),
    "email": fake.email(),
    "address": fake.address()
}

print(message)
