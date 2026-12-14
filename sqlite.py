import sqlite3
from pathlib import Path
#connect to sqlite3
db_file_path = Path(__file__).resolve().parent / "id.db"
connection=sqlite3.connect(db_file_path)

#create a cursor object to insert record,create table
cursor=connection.cursor()

#create table
table_info="""
create table StudentInfo(
Name varchar(20),
class varchar(20),
section varchar(20),
marks int
)
"""
cursor.execute(table_info)

#insert values
cursor.execute(
    """
Insert into Studentids values('suraj','data science','A',99)
"""
)
cursor.execute(
    """
Insert into Studentids values('kajol','stats','B',77)
"""
)
cursor.execute(
    """
Insert into Studentids values('sahil','physics','D',96)
"""
)
cursor.execute(
    """
Insert into Studentids values('rajdeep','Biology','C',99)
"""
)
cursor.execute(
    """
Insert into Studentids values('raj','science','A',44)
"""
)

#display
print("The inserted records are")
data=cursor.execute("""Select * from Studentids""")
for row in data:
    print(row)
connection.commit()
connection.close()
