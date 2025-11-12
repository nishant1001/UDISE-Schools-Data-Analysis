import requests
import pandas as pd
import time
from tqdm import tqdm

states = [
    "Assam",
    "Bihar",
    "Gujarat",
    "Himachal Pradesh",
    "Jharkhand",
    "Kerala",
    "Meghalaya",
    "Odisha",
    "Telangana",
    "Uttar Pradesh"
] 

SEARCH_URL = "https://kys.udiseplus.gov.in/webapp/api/search-school?searchType=1&searchParam={}"
TEACHER_URL = "https://kys.udiseplus.gov.in/webapp/api/school-statistics/enrolment-teacher?schoolId={}"

def get_teacher_data(school_id, retries=2, delay=3):
    url = TEACHER_URL.format(school_id)
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=20)
            if response.status_code == 200:
                data = response.json()
                if data.get("data"):
                    return data["data"]
                return {}
            else:
                print(f"Non-200 status {response.status_code} for {school_id}")
        except requests.exceptions.ReadTimeout:
            print(f"Timeout for schoolId {school_id} — retry {attempt+1}/{retries}")
        except Exception as e:
            print(f"Error fetching data for {school_id}: {e}")
        time.sleep(delay)
    return {}

all_records = []

for STATE in states:
    print(f"\nFetching schools in: {STATE}")
    try:
        response = requests.get(SEARCH_URL.format(STATE), timeout=20)
        data = response.json()
    except Exception as e:
        print(f"Error fetching schools for {STATE}: {e}")
        continue

    schools = []
    if data.get("data") and data["data"].get("content"):
        schools = data["data"]["content"]

    print(f"Found {len(schools)} schools for {STATE}")

    for s in tqdm(schools, desc=f"Processing schools in {STATE}"):
        school_id = s.get("schoolId")
        school_name = s.get("schoolName")

        if not school_id:
            continue

        t_data = get_teacher_data(school_id)

        record = {
            "state": STATE,
            "school_id": school_id,
            "school_name": school_name,
            "district": s.get("districtName"),
            "block": s.get("blockName"),
            "village": s.get("villageName"),
            "category": s.get("schCatDesc"),
            "management": s.get("schMgmtDesc"),
            "class_from": s.get("classFrm"),
            "class_to": s.get("classTo"),
            "status": s.get("schoolStatusName"),
            "last_modified_time": s.get("lastmodifiedTime"),
            "session_year": s.get("sessionYear"),
            "management_state_desc": s.get("schMgmtDescSt"),
            "latitude": s.get("latitude"),
            "longitude": s.get("longitude"),
            "total_students": t_data.get("totalCount"),
            "boys": t_data.get("totalBoy"),
            "girls": t_data.get("totalGirl"),
            "total_teachers": (t_data.get("totalTeacherCon", 0) or 0) + (t_data.get("totalTeacherReg", 0) or 0),
            "male_teachers": t_data.get("totalTeacherMale"),
            "female_teachers": t_data.get("totalTeacherFemale"),
        }

        all_records.append(record)
        time.sleep(0.4)

df = pd.DataFrame(all_records)
output_path = "All_States_Teacher_Data.xlsx"
df.to_excel(output_path, index=False)

print(f"\nDone! Data for {len(states)} state(s) saved to {output_path}")
df.head(10)