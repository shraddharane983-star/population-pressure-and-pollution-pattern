#[col for col in data.columns if col not in ['Country Code', 'Country Name']]

from sqlalchemy import create_engine # pip install SQLAlchemy
from sqlalchemy.engine import URL
import pyodbc # pip install pypyodbc
import pandas as pd # pip install pandas
import re

SERVER_NAME = r'localhost\SQLEXPRESS'
DATABASE_NAME = 'PowerBiReports'

excel_file = r'C:\Users\HP\Desktop\Population Pressure and Pollution Pattern\DataSet\combined_Pollution_data.csv'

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

df_melted = data.melt(id_vars=id_vars, value_vars=year_cols, var_name="Year", value_name="PollutionUnit")
df_melted["Year"] = df_melted["Year"].str.replace("YR", "", regex=False).str.strip()

print(id_vars)


# ===== STEP 7: Truncate table if exists/Create table if not exists =====
truncate_table_sql = """
IF EXISTS (SELECT * FROM sysobjects WHERE name='Tbl_WorldPollutionData' and xtype='U')
TRUNCATE TABLE DBO.Tbl_WorldPollutionData
"""

cursor.execute(truncate_table_sql)
conn.commit()

create_table_sql = """
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Tbl_WorldPollutionData' and xtype='U')
CREATE TABLE DBO.Tbl_WorldPollutionData (
    ID INT IDENTITY(1,1),
    CreatedDate DATETIME DEFAULT GETDATE(),
    CountryCode NVARCHAR(10),
    CountryName NVARCHAR(100),
    Year INT,
    PollutionUnit BIGINT,
    GasEmission NVARCHAR(100),
    ReasonOfEmission NVARCHAR(100),
    Indicator NVARCHAR(100)
);
"""

cursor.execute(create_table_sql)
conn.commit()

# ===== STEP 8: Insert data row by row =====
insert_sql = """
INSERT INTO DBO.Tbl_WorldPollutionData
(CountryCode, CountryName, Year, PollutionUnit,GasEmission,ReasonOfEmission,Indicator)
VALUES (?, ?, ?, ?, ?, ?, ?)
"""

for index, row in df_melted.iterrows():
    CountryCode=row.get("Country Code")
    CountryName=row.get("Country Name")
    Year=int(row["Year"])
    PollutionUnit=int(row["PollutionUnit"]) if pd.notnull(row["PollutionUnit"]) else None
    Indicator=row.get("Indicator")

    if Indicator is not None and 'EN.GHG.CH4' in Indicator:
        #print(Indicator)
        GasEmission='Methane (CH4)'
    elif Indicator is not None and 'EN.GHG.CO2' in Indicator:
        GasEmission='Carbon Dioxide (CO2)'
    elif Indicator is not None and 'EN.GHG.N2O' in Indicator:
        GasEmission='Nitrogen Dioxide (N2O)'
    elif Indicator is not None and 'EN.ATM.PM25' in Indicator:
        GasEmission='Particulate Matter with a diameter of 2.5 micrometers or less (PM25)'        
    else:
        GasEmission='Other'
        
    if Indicator is not None and 'AG.MT.CE.AR5' in Indicator:
        ReasonOfEmission='Agriculture (Mt CO2e)'
    elif Indicator is not None and 'WA.MT.CE.AR5' in Indicator:
        ReasonOfEmission='Waste (Mt CO2e)'
    elif Indicator is not None and 'BU.MT.CE.AR5' in Indicator:
        ReasonOfEmission='Building (Energy) (Mt CO2e)'
    elif Indicator is not None and 'IP.MT.CE.AR5' in Indicator:
        ReasonOfEmission='Industrial Processes (Mt CO2e)'
    elif Indicator is not None and 'TR.MT.CE.AR5' in Indicator:
        ReasonOfEmission='Transport (Energy) (Mt CO2e)'    
    elif Indicator is not None and 'IC.MT.CE.AR5' in Indicator:
        ReasonOfEmission='Industrial Combustion (Mt CO2e)'
    elif Indicator is not None and 'EN.ATM.PM25.MC.M3' in Indicator:
        ReasonOfEmission='PM2.5 mean annual exposure (micrograms per cubic meter)'    
    elif Indicator is not None and 'EN.ATM.PM25.MC.ZS' in Indicator:
        ReasonOfEmission='Percentage of population exposed to PM2.5 exceeding WHO guideline'    
    else:
        ReasonOfEmission='Other'
        
    #print(AgeBar)    

    cursor.execute(insert_sql,
                   CountryCode,
                   CountryName,
                   Year,
                   PollutionUnit,
                   GasEmission,
                   ReasonOfEmission,
                   Indicator
                   )
conn.commit()

# ===== STEP 9: Close connection =====
cursor.close()
conn.close()

print("Pollution data inserted successfully into MS SQL Server!")

