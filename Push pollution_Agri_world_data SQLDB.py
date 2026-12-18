#[col for col in data.columns if col not in ['Country Code', 'Country Name']]

from sqlalchemy import create_engine # pip install SQLAlchemy
from sqlalchemy.engine import URL
import pyodbc # pip install pypyodbc
import pandas as pd # pip install pandas
import re

SERVER_NAME = r'localhost\SQLEXPRESS'
DATABASE_NAME = 'PowerBiReports'


excel_file = r'C:\Users\HP\Desktop\Population Pressure and Pollution Pattern\DataSet\Pollution_data_agriculture.csv'

connection_string = f"""
    DRIVER={{SQL Server}};
    SERVER={SERVER_NAME};
    DATABASE={DATABASE_NAME};
    Trusted_Connection=yes;
"""
connection_url = URL.create('mssql+pyodbc', query={'odbc_connect': connection_string})
#enigne = create_engine(connection_url, module=pypyodbc)

conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

data = pd.read_csv(excel_file)
#print(data)

year_cols =[col for col in data.columns if col not in ['Area Code','Area Code (M49)','Area','Item Code', 'Item','Element Code','Element','Unit']]
#[col for col in df.columns if re.match(r"^\[?\d{4} population\]?$", col.strip()) or re.match(r"^\d{4} population$", col.strip())]

id_vars =[col for col in data.columns if col not in year_cols]

df_melted = data.melt(id_vars=id_vars, value_vars=year_cols, var_name="Year", value_name="Pollution")
df_melted["Year"] = df_melted["Year"].str.replace("Y", "", regex=False).str.strip()

print(id_vars)


# ===== STEP 7: Truncate table if exists/Create table if not exists =====
truncate_table_sql = """
IF EXISTS (SELECT * FROM sysobjects WHERE name='Tbl_WorldAgriPollutionData' and xtype='U')
TRUNCATE TABLE DBO.Tbl_WorldAgriPollutionData
"""

cursor.execute(truncate_table_sql)
conn.commit()

create_table_sql = """
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Tbl_WorldAgriPollutionData' and xtype='U')
CREATE TABLE DBO.Tbl_WorldAgriPollutionData (
    ID INT IDENTITY(1,1),
    CreatedDate DATETIME DEFAULT GETDATE(),
    CountryCode NVARCHAR(10) NULL,
    CountryName NVARCHAR(100),
    Year INT,
    Unit NVARCHAR(100),
    Pollution BIGINT,
    GasEmission NVARCHAR(100),
    ReasonOfEmission NVARCHAR(100)
);
"""

cursor.execute(create_table_sql)
conn.commit()

# ===== STEP 8: Insert data row by row =====
insert_sql = """
INSERT INTO DBO.Tbl_WorldAgriPollutionData
(CountryName, Year, unit, Pollution,GasEmission,ReasonOfEmission)
VALUES (?, ?, ?, ?, ?, ?)
"""

for index, row in df_melted.iterrows():
    #CountryCode=row.get("Country Code")
    CountryName=row.get("Area")
    Year=int(row["Year"])
    unit=row.get("Unit")
    Pollution=int(row["Pollution"]) if pd.notnull(row["Pollution"]) else None
    #Indicator=row.get("Indicator")
    GasEmission=row.get("Element")
    ReasonOfEmission=row.get("Item")
    #print(AgeBar)    

    cursor.execute(insert_sql,
                   CountryName,
                   Year,
                   unit,
                   Pollution,
                   GasEmission,
                   ReasonOfEmission
                   )
conn.commit()

# ===== STEP 9: Close connection =====
cursor.close()
conn.close()

print("Pollution data inserted successfully into MS SQL Server!")

