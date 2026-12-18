SELECT a.*
FROM PowerBiReports.dbo.Tbl_WorldUrbRurWisePopulationData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country;

SELECT a.*
FROM PowerBiReports.dbo.Tbl_WorldGenderWisePopulationData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country;

SELECT a.*
FROM PowerBiReports.dbo.Tbl_WorldPollutionData a
JOIN PowerBiReports.dbo.CountryMaster b
    ON a.CountryName = b.Country;