#[col for col in data.columns if col not in ['Country Code', 'Country Name']]

from sqlalchemy import create_engine # pip install SQLAlchemy
from sqlalchemy.engine import URL
import pyodbc # pip install pypyodbc
import pandas as pd # pip install pandas
import re

SERVER_NAME = r'localhost\SQLEXPRESS'
DATABASE_NAME = 'PowerBiReports'
excel_file = r'C:\Users\HP\Desktop\Population Pressure and Pollution Pattern\DataSet\population_total_age_gender_data.csv'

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

year_cols =[col for col in data.columns if col not in ['Country Code', 'Country Name','Indicator']]
#[col for col in df.columns if re.match(r"^\[?\d{4} population\]?$", col.strip()) or re.match(r"^\d{4} population$", col.strip())]

id_vars =[col for col in data.columns if col not in year_cols]

df_melted = data.melt(id_vars=id_vars, value_vars=year_cols, var_name="Year", value_name="Population")
df_melted["Year"] = df_melted["Year"].str.replace("YR", "", regex=False).str.strip()

print(id_vars)


# ===== STEP 7: Truncate table if exists/Create table if not exists =====
truncate_table_sql = """
IF EXISTS (SELECT * FROM sysobjects WHERE name='Tbl_WorldGenderWisePopulationData' and xtype='U')
TRUNCATE TABLE DBO.Tbl_WorldGenderWisePopulationData
"""

cursor.execute(truncate_table_sql)
conn.commit()

create_table_sql = """
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Tbl_WorldGenderWisePopulationData' and xtype='U')
CREATE TABLE DBO.Tbl_WorldGenderWisePopulationData (
    ID INT IDENTITY(1,1),
    CreatedDate DATETIME DEFAULT GETDATE(),
    CountryCode NVARCHAR(10),
    CountryName NVARCHAR(100),
    Year INT,
    Population BIGINT,
    Gender NVARCHAR(10),
    AgeBar NVARCHAR(50),
    Indicator NVARCHAR(100)
);
"""

cursor.execute(create_table_sql)
conn.commit()

# ===== STEP 8: Insert data row by row =====
insert_sql = """
INSERT INTO DBO.Tbl_WorldGenderWisePopulationData
(CountryCode, CountryName, Year, Population,Gender,AgeBar,Indicator)
VALUES (?, ?, ?, ?, ?, ?, ?)
"""

for index, row in df_melted.iterrows():
    CountryCode=row.get("Country Code")
    CountryName=row.get("Country Name")
    Year=int(row["Year"])
    Population=int(row["Population"]) if pd.notnull(row["Population"]) else None
    Indicator=row.get("Indicator")

    if Indicator is not None and 'FE.IN' in Indicator:
        #print(Indicator)
        Gender='Female'
    else:
        Gender='Male'
        #print(Indicator)
        
    if Indicator is not None and '0014' in Indicator:
        #print(Indicator)
        AgeBar='0-14'
    elif Indicator is not None and '1564' in Indicator:
        AgeBar='15-64'
    elif Indicator is not None and '65UP' in Indicator:
        AgeBar='64 Above'
    else:
        AgeBar='Other'
        
    #print(AgeBar)    

    cursor.execute(insert_sql,
                   CountryCode,
                   CountryName,
                   Year,
                   Population,
                   Gender,
                   AgeBar,
                   Indicator
                   )
conn.commit()

# ===== STEP 9: Close connection =====
cursor.close()
conn.close()

print("Population data inserted successfully into MS SQL Server!")

