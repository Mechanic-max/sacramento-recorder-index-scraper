import csv
import os
from pprint import pprint

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

COOKIES = {
    "HideDetails": "0",
}

API_TOKEN = os.getenv("RECORDER_API_TOKEN", "")
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Authorization": f"Bearer {API_TOKEN}" if API_TOKEN else "Bearer",
    "Connection": "keep-alive",
    "EncryptedKey": os.getenv("RECORDER_API_ENCRYPTED_KEY", ""),
    "Password": os.getenv("RECORDER_API_PASSWORD", ""),
    "Referer": "https://recordersdocumentindex.saccounty.net/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/127.0.0.0 Safari/537.36"
    ),
    "sec-ch-ua": '"Not)A;Brand";v="99", "Google Chrome";v="127", "Chromium";v="127"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
}

BASE_PARAMS = {
    "APN": "",
    "Acres": "",
    "AddressLineOne": "",
    "AddressLineTwo": "",
    "AreaCode": "",
    "Block": "",
    "BookNo": "",
    "BookType": "",
    "Building": "",
    "BuildingHigh": "",
    "BuildingLow": "",
    "ChildDocumentGlobalID": "",
    "City": "",
    "CityArea": "",
    "CityPhase": "",
    "CityVillageCode": "",
    "Code": "",
    "CornerLetter": "",
    "CornerNumber": "",
    "CountryCode": "",
    "County": "",
    "CountyCode": "",
    "Division": "",
    "DocNumberFrom": "",
    "DocNumberTo": "",
    "DocumentClass": "OfficialRecords",
    "EventDateFrom": "",
    "EventDateTo": "",
    "FilingCode": "400",
    "FilingCodeGroupID": "",
    "FilingCodeRefiners": "",
    "FirstName": "",
    "FirstQtrSect": "",
    "FrameNumberFrom": "",
    "FrameNumberThrough": "",
    "GarageHigh": "",
    "GarageLow": "",
    "GovernmentUnit": "",
    "HighLot": "",
    "Info": "",
    "IsBasicSearch": "false",
    "IsExactMatch": "",
    "LastName": "",
    "LegalDescription": "",
    "LotTract": "",
    "LotType": "",
    "LowLot": "",
    "MaxRecordedDate": "08/16/2024",
    "MiddleName": "",
    "MinRecordedDate": "01/01/2023",
    "Name": "",
    "NameRefiners": "",
    "NameTypeID": "0",
    "NotInSidwellFl": "",
    "NumAcres": "",
    "OneHalfCode": "",
    "PageNo": "",
    "PageNumberFrom": "",
    "PageNumberThrough": "",
    "ParentDocumentGlobalID": "",
    "PartOneCode": "",
    "PartTwoCode": "",
    "Pin": "",
    "PlatName": "",
    "PrimaryFirstName": "",
    "PrimaryLastName": "",
    "PrimaryMiddleName": "",
    "ProfileID": "Public",
    "PropertyID": "",
    "PropertyPhase": "",
    "PropertyUnit": "",
    "Range": "",
    "RangeDirection": "",
    "RefinementTokens": "",
    "RollNumber": "",
    "RollType": "",
    "Rows": "100",
    "SearchText": "a",
    "SecDocNumberFrom": "",
    "SecDocNumberTo": "",
    "SecondQtrSect": "",
    "SecondaryFirstName": "",
    "SecondaryLastName": "",
    "SecondaryMiddleName": "",
    "Section": "",
    "SectionHalf": "",
    "SectionLot": "",
    "SectionQuarters": "",
    "SheetNumberFrom": "",
    "SheetNumberThrough": "",
    "SortFields": "",
    "SortOrders": "",
    "SplitUnit": "",
    "StartRow": "0",
    "State": "",
    "Suffix": "",
    "TertiaryFirstName": "",
    "TertiaryLastName": "",
    "TertiaryMiddleName": "",
    "ThirdQtrSect": "",
    "TownCode": "",
    "TownDirection": "",
    "TownhomeID": "",
    "Township": "",
    "UnderPin": "",
    "YearRefiners": "",
    "ZipCode": "",
    "ZipCodeFour": "",
}

BASE_FIELDS = [
    "ID",
    "DocumentDate",
    "FilingCode",
    "Names_Part1",
    "Names_Part2",
    "DocumentNumber",
    "DocumentDateDetails",
    "FilingCodeName",
    "Description",
    "Source",
]


class RecorderIndexScraper:
    def __init__(self, output_file="document_data.csv"):
        self.count = 0
        self.output_file = output_file
        self.all_fieldnames = set(BASE_FIELDS)

    def target_url(self, params_send):
        response = requests.get(
            "https://recordersdocumentindex.saccounty.net/SearchServiceAPI/api/Search/GetSearchResults",
            params=params_send,
            cookies=COOKIES,
            headers=HEADERS,
            timeout=30,
        )
        response.raise_for_status()
        json_data = response.json()

        all_data = []

        for item in json_data.get("SearchResults", []):
            doc_id = item.get("ID")
            document_date = item.get("DocumentDate")
            filing_code = item.get("FilingCode")
            names_html = item.get("Names", "")

            soup = BeautifulSoup(names_html, "html.parser")
            clean_names = soup.get_text(separator="\n")
            name_parts = clean_names.split("\n", 1)

            names_part1 = name_parts[0] if len(name_parts) > 0 else ""
            names_part2 = name_parts[1] if len(name_parts) > 1 else ""

            response_details = requests.get(
                f"https://recordersdocumentindex.saccounty.net/SearchServiceAPI/api/search/GetDocumentDetails/{doc_id}",
                cookies=COOKIES,
                headers=HEADERS,
                timeout=30,
            )
            response_details.raise_for_status()
            document_summary = response_details.json().get("DocumentSummary", {})
            document_number = document_summary.get("DocumentNumber")
            document_date_details = document_summary.get("DocumentDate")
            source = document_summary.get("Source")

            filing_codes = document_summary.get("FilingCodes", [])
            if filing_codes:
                filing_code_name = filing_codes[0].get("FilingCodeName")
                description = filing_codes[0].get("Description")
            else:
                filing_code_name = None
                description = None

            response_names = requests.get(
                f"https://recordersdocumentindex.saccounty.net/SearchServiceAPI/api/search/GetNamesForPagination/{doc_id}/1/1000",
                cookies=COOKIES,
                headers=HEADERS,
                timeout=30,
            )
            response_names.raise_for_status()
            response_names_json = response_names.json()

            row_data = {
                "ID": doc_id,
                "DocumentDate": document_date,
                "FilingCode": filing_code,
                "Names_Part1": names_part1,
                "Names_Part2": names_part2,
                "DocumentNumber": document_number,
                "DocumentDateDetails": document_date_details,
                "FilingCodeName": filing_code_name,
                "Description": description,
                "Source": source,
            }

            for index, name_entry in enumerate(
                response_names_json.get("NamesForPagination", [])
            ):
                row_data[f"NameTypeDesc_{index + 1}"] = name_entry.get("NameTypeDesc")
                row_data[f"Fullname_{index + 1}"] = name_entry.get("Fullname")
                self.all_fieldnames.update(
                    [f"NameTypeDesc_{index + 1}", f"Fullname_{index + 1}"]
                )

            pprint(row_data)
            self.count += 1
            print(f"Number of records saved: {self.count}")
            all_data.append(row_data)

        with open(self.output_file, "a", newline="", encoding="utf-8") as csvfile:
            fieldnames = list(self.all_fieldnames)
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            if csvfile.tell() == 0:
                writer.writeheader()
            writer.writerows(all_data)


if __name__ == "__main__":
    scraper = RecorderIndexScraper()

    response = requests.get(
        "https://recordersdocumentindex.saccounty.net/SearchServiceAPI/api/Search/GetSearchResults",
        params=BASE_PARAMS,
        cookies=COOKIES,
        headers=HEADERS,
        timeout=30,
    )
    response.raise_for_status()
    json_data = response.json()

    no_of_records = int(json_data["ResultCount"])
    total_no_of_pages = no_of_records // 100
    print("Total number of pages:", total_no_of_pages)

    for page in range(total_no_of_pages):
        page_params = {**BASE_PARAMS, "StartRow": str(page * 100)}
        scraper.target_url(page_params)
