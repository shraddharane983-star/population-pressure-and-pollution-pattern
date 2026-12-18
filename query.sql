-- Agriculture Pollution Table: Check the different types of gas emissions available for India in 2022

SELECT DISTINCT GasEmission
FROM PowerBiReports.dbo.Tbl_WorldAgriPollutionData
WHERE CountryName = 'india'
  AND ISNULL(Pollution, 0) > 0
  AND Year = '2022';


-- Pollution Table: Display agriculture-related pollution records for India in 2022

SELECT *
FROM PowerBiReports.dbo.Tbl_WorldPollutionData
WHERE CountryName = 'india'
  AND ISNULL(PollutionUnit, 0) > 0
  AND Year = '2022'
  AND ReasonOfEmission LIKE '%agr%';


-- Agriculture Pollution Table: Calculate total pollution from selected gas emissions for India in 2022

SELECT SUM(Pollution) / 1000 AS TotalPollution
FROM PowerBiReports.dbo.Tbl_WorldAgriPollutionData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country
WHERE b.Country = 'india'
  AND Year = '2022'
  AND GasEmission IN
  (
      'Emissions (CO2)',
      'Emissions (CH4)',
      'Emissions (N2O)',
      'Energy Use (Coal)'
  );


-- Pollution Table: Calculate total agriculture-related pollution for India in 2022

SELECT SUM(PollutionUnit) AS TotalPollution
FROM PowerBiReports.dbo.Tbl_WorldPollutionData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country
WHERE b.Country = 'india'
  AND ReasonOfEmission LIKE '%agri%'
  AND Year = '2022';


-- Urban/Rural Population Table: Retrieve country-wise urban and rural population data

SELECT
    a.CountryCode,
    a.CountryName,
    [Year],
    [Population] / 10000000 AS [Population],
    a.Category
FROM PowerBiReports.dbo.Tbl_WorldUrbRurWisePopulationData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country;


-- Gender-wise Population Table: Calculate India's population for each age group in 2024

SELECT
    SUM([Population]) / 10000000 AS [Population],
    AgeBar
FROM PowerBiReports.dbo.Tbl_WorldGenderWisePopulationData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country
WHERE b.Country = 'india'
  AND Year = '2024'
GROUP BY AgeBar;


-- Urban/Rural Population Table: Display all records to check and verify the data

SELECT *
FROM PowerBiReports.dbo.Tbl_WorldUrbRurWisePopulationData;