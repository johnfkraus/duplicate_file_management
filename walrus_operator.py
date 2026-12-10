import uuid

data = [
    {
        "name": "Joe",
        "age": "20",
        "address": {
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": "10001",
        },
        "selector": {
            "email_address": [
                {
                    "value": "joe@abcd.com",
                    "id": "123456789",
                },
                {
                    "value": "spiderkash@abcd.com",
                    "id": "223456333",
                },
            ]
        }
    },
    {
        "name": "Snooki",
        "age": "23",
        "address": {
            "street": "3333 Jersey Street",
            "city": "Jersey City",
            "state": "NJ",
            "zip": "13001",
        },
        "selector": {
            "email_address": [
                {
                    "value": "snooki@abcd.com",
                    "id": "823456789",
                },
                {
                    "value": "spidersnooki@abcd.com",
                    "id": "923456223",
                },
            ]
        }
    }
]
tables = {
    "address": [],
    "selector": [],
    "person_bio": []
}
for person_bio in data:
    if address := person_bio.get("address"):
        address["id"] = str(uuid.uuid4())
        # print(address)
        tables['address'].append(address)

    if selector := person_bio.get("selector"):
        selector["id"] = 'selector_' + str(uuid.uuid4())
        tables['selector'].append(selector)

        if email_addresses := selector.get("email_address"):
            for email_address in email_addresses:
                email_address["id"] = str(uuid.uuid4())
                email_address["selector_uuid"] = selector["id"]

        del selector["email_address"]

    del person_bio["address"]
    del person_bio["selector"]
    tables['person_bio'].append(person_bio)
    print(tables)

for key in tables.keys():
    print(key + ":")
    print(tables[key])