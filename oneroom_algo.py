import requests
import json
import pandas as pd
import csv

class oneRoom_Algo():
    def __init__(self) :
        super().__init__()
        
        self.get_oneroom_id()
        
    def get_city_id(self):
            self.input_city_Number = 4100000000
            self.down_url = f'https://new.land.naver.com/api/regions/list?cortarNo={self.input_city_Number}'
            self.r = requests.get(self.down_url,data={"sameAddressGroup":"false"},headers={
                "Accept-Encoding": "gzip",
                "Host": "new.land.naver.com",
                "Referer": "https://new.land.naver.com/complexes/102378?ms=37.5018495,127.0438028,16&a=APT&b=A1&e=RETAIL",
                "Sec-Fetch-Dest": "empty",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Site": "same-origin",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/86.0.4240.198 Safari/537.36"
            })
            self.r.encoding = "utf-8-sig"
            self.temp=json.loads(self.r.text)
            self.region = dict(zip(list(pd.DataFrame(self.temp['regionList'])["cortarName"]),
                                    list(pd.DataFrame(self.temp['regionList'])["cortarNo"])))
            print(self.region)
            return self.region
    
    def get_dong_info(self):
        sido_code = 4111700000
        self.down_url = f'https://new.land.naver.com/api/regions/list?cortarNo={sido_code}'
        self.r = requests.get(self.down_url,data={"sameAddressGroup":"false"},headers={
            "Accept" : "*/*",
            "Accept-Encoding": "gzip",
            "Host": "new.land.naver.com",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/86.0.4240.198 Safari/537.36"
        })
        self.r.encoding = "utf-8-sig"
        self.temp=json.loads(self.r.text)
        self.dong_region = dict(zip(list(pd.DataFrame(self.temp['regionList'])["cortarName"]),
                                 list(pd.DataFrame(self.temp['regionList'])["cortarNo"])))
        print(self.dong_region)
        return self.dong_region
    
    def get_oneroom_id(self):
        dong_code = 4111710200
        self.down_url = f'https://new.land.naver.com/api/articles?cortarNo={dong_code}&order=rank&realEstateType=APT%3AOPST%3AABYG%3AOBYG%3AGM%3AOR%3AVL%3ADDDGG%3AJWJT%3ASGJT%3AHOJT&tradeType=&tag=%3A%3A%3A%3A%3A%3A%3ASMALLSPCRENT%3AONEROOM&rentPriceMin=0&rentPriceMax=30&priceMin=0&priceMax=900000000&areaMin=0&areaMax=900000000&oldBuildYears&recentlyBuildYears&minHouseHoldCount&maxHouseHoldCount&showArticle=false&sameAddressGroup=false&minMaintenanceCost&maxMaintenanceCost&priceType=RETAIL&directions=&page=1&articleState'
        self.r = requests.get(self.down_url,data={"sameAddressGroup":"false"},headers={
            "Accept" : "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Authorization" : "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6IlJFQUxFU1RBVEUiLCJpYXQiOjE2ODkzMTUwNTMsImV4cCI6MTY4OTMyNTg1M30.d2xpQziG0cvM1fVhT_vZrotBZ3VDyM9NlRdwgFcPOuI",
            "Host": "new.land.naver.com",
            "Sec-Fetch-Dest": "empty",
            "Referer" : "https://new.land.naver.com/rooms?ms=37.273673,127.057235,16&a=APT:OPST:ABYG:OBYG:GM:OR:VL:DDDGG:JWJT:SGJT:HOJT&d=30&e=RETAIL&aa=SMALLSPCRENT&ae=ONEROOM",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/86.0.4240.198 Safari/537.36"
        })
        self.r.encoding = "utf-8-sig"
        self.temp=json.loads(self.r.text)
        articleNos = [article['articleNo'] for article in self.temp['articleList']]
        print(articleNos)
        
        
        
oneRoom_Algo()