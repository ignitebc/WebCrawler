import csv
import json
import threading
from typing import Dict, List, Any, Optional, Tuple
import os
import sys
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from concurrent.futures import ThreadPoolExecutor, as_completed
from PyQt5.QtWidgets import QMessageBox, QApplication

class algo:
    _file_lock = threading.Lock()

    def __init__(self, max_workers: int = 10, req_timeout: int = 10):
        super().__init__()

        self.max_workers = max_workers
        self.req_timeout = req_timeout

        self.m_input_Authorization = ""
        self.m_input_cookie = ""

        self.m_input_city_Number = ""

        # 세션 구성: 연결 풀 + 재시도
        self.session = requests.Session()

        retry = Retry(
            total=5,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset(["GET"]),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry, pool_connections=50, pool_maxsize=50)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        # 토큰 로드
        self.m_input_Authorization, self.m_input_cookie = self.get_api_key()

    def _headers(self, referer: Optional[str] = None) -> Dict[str, str]:
        return {
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br, zstd",
            "Accept-Language": "ko,en-US;q=0.9,en;q=0.8",
            "Authorization": self.m_input_Authorization,
            "Cookie": self.m_input_cookie,
            "Referer": referer or "https://new.land.naver.com/complexes?ms=37.3645086,127.1072692,16&a=APT:ABYG:JGC:PRE&e=RETAIL",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
        }
        
    def _get_json(self, url: str, params: Optional[Dict[str, Any]] = None, referer: Optional[str] = None) -> Dict[str, Any]:
        r = self.session.get(
            url,
            params=params,
            headers=self._headers(referer),
            timeout=self.req_timeout,
        )
        r.encoding = "utf-8-sig"

        if not r.ok:
            return {}

        try:
            return r.json()
        except Exception:
            try:
                return json.loads(r.text)
            except Exception:
                return {}

    def first_Page(self) -> Dict[str, str]:
        url = "https://new.land.naver.com/api/regions/list"
        temp = self._get_json(url, params={"cortarNo": "0000000000", "sameAddressGroup": "false"})

        region_list = temp.get("regionList", [])
        # pandas 제거 (불필요 오버헤드)
        return {x.get("cortarNo"): x.get("cortarName") for x in region_list if x.get("cortarNo") and x.get("cortarName")}

    def get_city_id(self) -> Dict[str, str]:
        url = "https://new.land.naver.com/api/regions/list"
        temp = self._get_json(url, params={"cortarNo": self.m_input_city_Number, "sameAddressGroup": "false"})

        region_list = temp.get("regionList", [])
        return {x.get("cortarName"): x.get("cortarNo") for x in region_list if x.get("cortarName") and x.get("cortarNo")}

    def get_dong_info(self, sido_code: str) -> Dict[str, str]:
        url = "https://new.land.naver.com/api/regions/list"
        temp = self._get_json(url, params={"cortarNo": sido_code, "sameAddressGroup": "false"})

        region_list = temp.get("regionList", [])
        return {x.get("cortarName"): x.get("cortarNo") for x in region_list if x.get("cortarName") and x.get("cortarNo")}

    def get_apt_id(self, dong_code: str) -> List[str]:
        url = "https://new.land.naver.com/api/regions/complexes"
        params = {
            "cortarNo": dong_code,
            "realEstateType": "APT:ABYG:JGC:PRE",
            "order": "",
            "sameAddressGroup": "false",
        }
        temp = self._get_json(url, params=params)

        complex_list = temp.get("complexList", [])
        return [x.get("complexNo") for x in complex_list if x.get("complexNo")]

    def info_apt(self, apt_id: str) -> List[Any]:
        url = f"https://new.land.naver.com/api/complexes/{apt_id}"
        temp = self._get_json(url, params={"sameAddressGroup": "false"}, referer=f"https://new.land.naver.com/complexes/{apt_id}?a=APT:ABYG:JGC:PRE&e=RETAIL")

        complexdetail = temp.get("complexDetail", {}) or {}
        apt_name = complexdetail.get("complexName", "X")
        peopleCount = complexdetail.get("totalHouseholdCount", "X")
        area1 = complexdetail.get("batlRatio", "X")
        area2 = complexdetail.get("btlRatio", "X")
        address1 = complexdetail.get("roadAddressPrefix", "X")
        address2 = complexdetail.get("roadAddress", "X")
        allPyoeng = complexdetail.get("pyoengNames", "X")
        return [apt_name, peopleCount, area1, area2, address1, address2, allPyoeng]

    def info_individual_apt_id(self, apt_id: str) -> List[str]:
        url = f"https://new.land.naver.com/api/articles/complex/{apt_id}"
        params = {
            "realEstateType": "APT:ABYG:JGC:PRE",
            "tradeType": "",
            "tag": "::::::::",
            "rentPriceMin": 0,
            "rentPriceMax": 900000000,
            "priceMin": 0,
            "priceMax": 900000000,
            "areaMin": 0,
            "areaMax": 900000000,
            "showArticle": "false",
            "sameAddressGroup": "false",
            "priceType": "RETAIL",
            "page": 1,
            "complexNo": apt_id,
            "type": "list",
            "order": "rank",
        }
        temp = self._get_json(url, params=params, referer=f"https://new.land.naver.com/complexes/{apt_id}?a=APT:ABYG:JGC:PRE&e=RETAIL")
        article_list = temp.get("articleList", []) or []
        return [x.get("articleNo") for x in article_list if x.get("articleNo")]

    def info_individual_apt(self, article_no: str) -> Dict[str, Any]:
        url = f"https://new.land.naver.com/api/articles/{article_no}"
        temp = self._get_json(url, params={"complexNo": ""})
        return temp or {}
    
    def get_base_path(self):
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        
        return os.path.dirname(os.path.abspath(__file__))
    
    def get_api_key(self):
        base_path = self.get_base_path()
        file_path = os.path.join(base_path, "api_token.txt")

        if not os.path.exists(file_path):
            # QApplication 인스턴스 확보 (exe에서도 안전)
            app = QApplication.instance()
            if app is None:
                app = QApplication(sys.argv)

            QMessageBox.critical(
                None,
                "오류",
                "api_token이 없습니다.\n\n"
                "exe 파일과 같은 폴더에 api_token.txt를 두고 다시 실행하세요."
            )

            # 강제 종료 (정상 종료 코드)
            sys.exit(1)

        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        cookie = ""
        authorization = ""

        for line in text.splitlines():
            if line.startswith("Cookie:"):
                cookie = line[len("Cookie:"):].strip()
            elif line.startswith("Authorization:"):
                authorization = line[len("Authorization:"):].strip()

        return authorization, cookie



    def get_city_method(self, city_Number: str) -> Dict[str, str]:
        self.m_input_city_Number = city_Number
        return self.get_city_id()

    def _bulk_append_csv(self, filename: str, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
        if not rows:
            return

        # 여러 스레드가 동시에 append하므로 lock 필수
        with algo._file_lock:
            with open(filename, mode="a", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                if f.tell() == 0:
                    writer.writeheader()
                writer.writerows(rows)

    def get_apt_list(self, dong_Number: str) -> None:
        """
        기존처럼 CSV로 저장은 유지하되,
        - HTTP 호출을 내부 병렬화
        - CSV를 bulk write
        """

        apt_ids = self.get_apt_id(dong_Number)
        if not apt_ids:
            return

        apt_info_rows: List[Dict[str, Any]] = []
        article_rows: List[Dict[str, Any]] = []

        # 1) 단지별: (단지정보 + 매물번호목록) 병렬
        article_no_all: List[str] = []

        def fetch_complex(apt_id: str):
            info = self.info_apt(apt_id)
            article_nos = self.info_individual_apt_id(apt_id)
            return apt_id, info, article_nos

        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futures = [ex.submit(fetch_complex, apt_id) for apt_id in apt_ids]
            for fu in as_completed(futures):
                apt_id, info, article_nos = fu.result()

                # 단지정보 row 만들기
                apt_info_rows.append({
                    "단지명": info[0],
                    "단지총세대수": info[1],
                    "용적률": info[2],
                    "건폐율": info[3],
                    "주소": f"{info[4]}, {info[5]}",
                    "면적": info[6],
                })

                # 매물번호 누적
                if article_nos:
                    article_no_all.extend(article_nos)

        # 단지 정보 CSV bulk write
        self._bulk_append_csv(
            "apt_infomation.csv",
            ["단지명", "단지총세대수", "용적률", "건폐율", "주소", "면적"],
            apt_info_rows
        )

        # 2) 매물 상세 병렬
        if not article_no_all:
            return

        def fetch_article(article_no: str):
            return article_no, self.info_individual_apt(article_no)

        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futures = [ex.submit(fetch_article, no) for no in article_no_all]
            for fu in as_completed(futures):
                _, data = fu.result()
                if not data:
                    continue

                articleAddition = data.get("articleAddition") or {}
                articleDetail = data.get("articleDetail") or {}
                articleFacility = data.get("articleFacility") or {}
                articleRealtor = data.get("articleRealtor") or {}
                articleSpace = data.get("articleSpace") or {}

                article_rows.append({
                    "단지명": articleDetail.get("aptName", ""),
                    "사용승인일": articleDetail.get("aptUseApproveYmd", ""),
                    "건설사": articleDetail.get("aptConstructionCompanyName", ""),
                    "동": articleDetail.get("buildingName", ""),
                    "거래방식": articleDetail.get("tradeTypeName", ""),
                    "금액(최소,최대)": f"{articleAddition.get('sameAddrMinPrc','')}/{articleAddition.get('sameAddrMaxPrc','')}",
                    "매물특징": articleAddition.get("articleFeatureDesc", ""),
                    "공급/전용면적": f"{articleSpace.get('supplySpace','')}/{articleSpace.get('exclusiveSpace','')}",
                    "해당층/총층": f"{articleAddition.get('floorInfo','')}층",
                    "방수/욕실수": f"{articleDetail.get('roomCount','')}개/{articleDetail.get('bathroomCount','')}개",
                    "관리비": articleDetail.get("monthlyManagementCost", ""),
                    "방향": f"{articleAddition.get('direction','')}/{articleFacility.get('directionBaseTypeName','')}",
                    "현관구조": articleFacility.get("entranceTypeName", ""),
                    "난방(방식/연료)": f"{articleDetail.get('aptHeatMethodTypeName','')}/{articleDetail.get('aptHeatFuelTypeName','')}",
                    "입주가능일": articleDetail.get("moveInTypeName", ""),
                    "해당면적세대수": articleDetail.get("householdCountByPtp", ""),
                    "총주차대수": articleDetail.get("aptParkingCount", ""),
                    "세대당주차대수": f"세대당 : {articleDetail.get('aptParkingCountPerHousehold','')}",
                    "중개사": f"{articleRealtor.get('realtorName','')}/{articleRealtor.get('representativeName','')}/{articleRealtor.get('representativeTelNo','')}",
                })

        # 매물 CSV bulk write
        self._bulk_append_csv(
            "data_apt.csv",
            ["단지명", "사용승인일", "건설사", "동", "거래방식", "금액(최소,최대)", "매물특징",
             "공급/전용면적", "해당층/총층", "방수/욕실수", "관리비", "방향", "현관구조",
             "난방(방식/연료)", "입주가능일", "해당면적세대수", "총주차대수", "세대당주차대수", "중개사"],
            article_rows
        )
