from datetime import datetime

import pandas as pd
import pytest


@pytest.fixture
def raw_member_df():
    rows = [
        {"Unique ID": 1, "Member Name": "Mike", "Tier Type": "Gld", "Date of Birth": None,
         "Date of Enrollment": datetime(2020, 1, 1), "Date of Flight": datetime(2022, 8, 1),
         "SOURCE_COUNTRY": "AUS", "SOURCE_FILE": "AUS.xlsx", "SOURCE_ROW_NUMBER": 1},
        {"Unique ID": 2, "Member Name": "Jonnathan", "Tier Type": "Slv", "Date of Birth": None,
         "Date of Enrollment": "2021-13-13", "Date of Flight": datetime(2022, 1, 1),
         "SOURCE_COUNTRY": "AUS", "SOURCE_FILE": "AUS.xlsx", "SOURCE_ROW_NUMBER": 2},
        {"Unique ID": 3, "Member Name": "Cristina", "Tier Type": "Plt", "Date of Birth": None,
         "Date of Enrollment": datetime(2021, 1, 1), "Date of Flight": datetime(2022, 3, 20),
         "SOURCE_COUNTRY": "AUS", "SOURCE_FILE": "AUS.xlsx", "SOURCE_ROW_NUMBER": 3},
        {"ID": 1, "Name": "Sam", "TierCode": "Gld", "EnrollmentDate": 1052022,
         "FlightDate": 8202022, "SOURCE_COUNTRY": "USA", "SOURCE_FILE": "USA.xlsx", "SOURCE_ROW_NUMBER": 1},
        {"ID": 2, "Name": "John", "TierCode": "Slv", "EnrollmentDate": 6152022,
         "FlightDate": 1152022, "SOURCE_COUNTRY": "USA", "SOURCE_FILE": "USA.xlsx", "SOURCE_ROW_NUMBER": 2},
        {"ID": 3, "Name": "Mike", "TierCode": "Plt", "EnrollmentDate": 12282021,
         "FlightDate": 12302021, "SOURCE_COUNTRY": "USA", "SOURCE_FILE": "USA.xlsx", "SOURCE_ROW_NUMBER": 3},
        {"ID": 1, "Name": "Vikas", "DOB": None, "TierCode": "Gld", "EnrollmentDate": "2020-01-01",
         "Flight Date": "2022-06-15", "Individual or Corporate": "I", "SOURCE_COUNTRY": "IND",
         "SOURCE_FILE": "IND.xlsx", "SOURCE_ROW_NUMBER": 1},
        {"ID": 2, "Name": "Rahul", "DOB": None, "TierCode": "Slv", "EnrollmentDate": "2020-01-01",
         "Flight Date": "2022-03-10", "Individual or Corporate": "C", "SOURCE_COUNTRY": "IND",
         "SOURCE_FILE": "IND.xlsx", "SOURCE_ROW_NUMBER": 2},
        {"ID": 3, "Name": "Sameer", "DOB": None, "TierCode": "Plt", "EnrollmentDate": "2020-01-01",
         "Flight Date": "2022-02-25", "Individual or Corporate": "I", "SOURCE_COUNTRY": "IND",
         "SOURCE_FILE": "IND.xlsx", "SOURCE_ROW_NUMBER": 3},
    ]
    return pd.DataFrame(rows)
