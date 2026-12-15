from database import (
    save_to_database,
    view_records,
    update_record,
    delete_record
)

import pandas as pd

# Sample data for testing
data = {
    "Name": ["Ravi", "Priya"],
    "Age": [21, 22],
    "Marks": [85, 90]
}

df = pd.DataFrame(data)

# CREATE
save_to_database(df)

# READ
view_records()

# UPDATE
update_record(
    1,
    {"Name": "Ravi Kumar", "Age": 21, "Marks": 95}
)

# DELETE
delete_record(2)

# READ again
view_records()