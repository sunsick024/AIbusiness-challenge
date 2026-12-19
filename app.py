import streamlit as st
import pandas as pd
import numpy as np
import io

st.set_page_config(page_title="멍BTI - 나와 맞는 반려견 찾기", page_icon="🐶", layout="centered")

PASSWORD = "kmis"

# ---------------------------------------------------------------
# 데이터: Kaggle "Dog Breeds" (sujaykapadnis/dog-breeds, AKC 기반)
# breed_traits.csv + breed_rank.csv 를 병합한 뒤 인기 순위 120위 이내 견종(특성 1~5점)만 코드에 포함
# ---------------------------------------------------------------
# 사용 데이터(인기 상위 120종)를 코드 안에 직접 포함 -> 별도 csv 파일 불필요
DATA_CSV = """Breed,Energy Level,Adaptability Level,Mental Stimulation Needs,Coat Grooming Frequency,Shedding Level,Good With Young Children,Barking Level,Trainability Level,Rank2020,Image
Retrievers (Labrador),5,5,4,2,4,5,3,5,1,https://www.akc.org/wp-content/uploads/2017/11/Labrador-Retriever-illustration.jpg
French Bulldogs,3,5,3,1,3,5,1,4,2,https://www.akc.org/wp-content/uploads/2017/11/French-Bulldog-Illo-2.jpg
German Shepherd Dogs,5,5,5,2,4,5,3,5,3,https://www.akc.org/wp-content/uploads/2017/11/German-Shepherd-Dog-Illo-2.jpg
Retrievers (Golden),3,5,4,2,4,5,1,5,4,https://www.akc.org/wp-content/uploads/2017/11/Golden-Retriever-Illo-2.jpg
Bulldogs,3,3,3,3,3,3,2,4,5,https://www.akc.org/wp-content/uploads/2017/11/Bulldog-Illo-2.jpg
Poodles,4,4,5,4,1,5,4,5,6,https://www.akc.org/wp-content/uploads/2017/11/Standard-Poodle-illustration.jpg
Beagles,4,4,4,2,3,5,4,3,7,https://www.akc.org/wp-content/uploads/2017/11/Beagle-Illo-2.jpg
Rottweilers,3,4,5,1,3,3,1,5,8,https://www.akc.org/wp-content/uploads/2017/11/Rottweiler-Illo-2.jpg
Pointers (German Shorthaired),5,4,5,2,3,5,3,5,9,https://www.akc.org/wp-content/uploads/2017/11/German-Shorthaired-Pointer-Illo-2.jpg
Dachshunds,3,4,3,2,2,3,5,4,10,https://www.akc.org/wp-content/uploads/2017/11/Dachshund-Illo-2.jpg
Pembroke Welsh Corgis,4,4,4,2,4,3,4,4,11,https://www.akc.org/wp-content/uploads/2017/11/Pembroke-Welsh-Corgi-Illo-2.jpg
Australian Shepherds,5,3,5,2,3,5,3,5,12,https://www.akc.org/wp-content/uploads/2017/11/Australian-Shepherd-Illo-2.jpg
Yorkshire Terriers,4,5,4,5,1,5,4,4,13,https://www.akc.org/wp-content/uploads/2017/11/Yorkshire-Terrier-Illo-2.jpg
Boxers,4,3,4,2,2,5,3,4,14,https://www.akc.org/wp-content/uploads/2017/11/Boxer-Illo-2.jpg
Great Danes,4,4,4,1,3,3,3,3,15,https://www.akc.org/wp-content/uploads/2017/11/Great-Dane-Illo-2.jpg
Siberian Huskies,5,4,4,2,4,5,5,3,16,https://www.akc.org/wp-content/uploads/2017/11/Siberian-Husky-Illo.jpg
Cavalier King Charles Spaniels,3,3,3,2,2,5,3,4,17,https://www.akc.org/wp-content/uploads/2017/11/Cavalier-King-Charles-Spaniel-illo-2.jpg
Doberman Pinschers,5,4,4,1,4,5,3,5,18,https://www.akc.org/wp-content/uploads/2017/11/Doberman-Pinscher-illustration.jpg
Miniature Schnauzers,3,5,4,4,3,5,5,5,19,https://www.akc.org/wp-content/uploads/2017/11/Miniature-Schnauzer-Illo-2.jpg
Shih Tzu,3,5,3,4,1,5,3,4,20,https://www.akc.org/wp-content/uploads/2017/11/Shih-Tzu-Illo-2.jpg
Boston Terriers,4,3,3,2,2,5,2,4,21,https://www.akc.org/wp-content/uploads/2017/11/Boston-Terrier-Illo-2.jpg
Bernese Mountain Dogs,4,4,3,3,5,5,3,4,22,https://www.akc.org/wp-content/uploads/2017/11/Bernese-Mountain-Dog-Illo-2.jpg
Pomeranians,3,4,3,3,2,3,4,3,23,https://www.akc.org/wp-content/uploads/2017/11/Pomeranian-Illo-2.jpg
Havanese,3,5,3,3,2,5,4,4,24,https://www.akc.org/wp-content/uploads/2017/11/Havanese-Illo-2.jpg
Cane Corso,4,3,3,1,2,3,3,4,25,https://www.akc.org/wp-content/uploads/2017/11/Cane-Corso-Illo-2.jpg
Spaniels (English Springer),4,4,4,2,3,3,3,5,26,https://www.akc.org/wp-content/uploads/2017/11/English-Springer-Spaniel-Illo-2.jpg
Shetland Sheepdogs,4,5,4,3,3,5,5,5,27,https://www.akc.org/wp-content/uploads/2017/11/Shetland-Sheepdog-Illo-2.jpg
Brittanys,5,3,4,3,3,4,3,5,28,https://www.akc.org/wp-content/uploads/2017/11/Brittany-Illo-2.jpg
Pugs,3,5,3,2,4,5,1,4,29,https://www.akc.org/wp-content/uploads/2017/11/Pug-Illo-2.jpg
Spaniels (Cocker),4,4,3,4,3,5,3,4,30,https://www.akc.org/wp-content/uploads/2017/11/Cocker-Spaniel-Illo-2.jpg
Miniature American Shepherds,5,4,5,3,3,5,3,5,31,https://www.akc.org/wp-content/uploads/2017/11/Miniature-American-Shepherd-illustration.jpg
Border Collies,5,5,5,3,3,3,4,5,32,https://www.akc.org/wp-content/uploads/2017/11/Border-Collie-Illo-2.jpg
Mastiffs,3,4,3,1,3,5,1,3,33,https://www.akc.org/wp-content/uploads/2017/11/Mastiff-Illo-2.jpg
Chihuahuas,4,4,3,1,2,1,5,3,34,https://www.akc.org/wp-content/uploads/2017/11/Chihuahua-Illo-2.jpg
Vizslas,5,5,5,2,3,5,3,5,35,https://www.akc.org/wp-content/uploads/2017/11/Vizsla-Illo-2.jpg
Basset Hounds,2,3,3,3,2,5,4,3,36,https://www.akc.org/wp-content/uploads/2017/11/Basset-Hound-Illo-2.jpg
Belgian Malinois,4,3,4,2,3,3,3,5,37,https://www.akc.org/wp-content/uploads/2017/11/Belgian-Malinois-Illo-2.jpg
Maltese,3,4,3,4,1,3,3,3,38,https://www.akc.org/wp-content/uploads/2017/11/Maltese-Illo-2.jpg
Weimaraners,5,4,5,2,3,5,3,5,39,https://www.akc.org/wp-content/uploads/2017/11/Weimaraner-Illo.jpg
Collies,3,4,3,3,3,5,5,4,40,https://www.akc.org/wp-content/uploads/2017/11/Collie-Illo-2.jpg
Newfoundlands,3,4,3,2,3,5,1,3,41,https://www.akc.org/wp-content/uploads/2017/11/Newfoundland-Illo-2.jpg
Rhodesian Ridgebacks,3,4,4,2,3,5,2,4,42,https://www.akc.org/wp-content/uploads/2017/11/Rhodesian-Ridgeback-Illo-2.jpg
Shiba Inu,3,3,4,2,3,3,3,2,43,https://www.akc.org/wp-content/uploads/2017/11/Shiba-Inu-Illo-2.jpg
West Highland White Terriers,4,4,4,3,3,5,5,3,44,https://www.akc.org/wp-content/uploads/2017/11/West-Highland-White-Terrier-Illo-2.jpg
Bichons Frises,4,4,3,5,1,5,3,4,45,https://www.akc.org/wp-content/uploads/2017/11/Bichon-Frise-Illo-2.jpg
Bloodhounds,3,3,3,2,3,3,5,4,46,https://www.akc.org/wp-content/uploads/2017/11/Bloodhound-Illo-2.jpg
Spaniels (English Cocker),3,4,4,3,3,5,3,4,47,https://www.akc.org/wp-content/uploads/2017/11/English-Cocker-Spaniel-illustration.jpg
Akitas,4,3,3,3,3,3,2,3,48,https://s3.amazonaws.com/cdn-origin-etr.akc.org/wp-content/uploads/2017/11/06155318/Akita-illustration.jpg
Portuguese Water Dogs,5,5,5,4,2,5,3,5,49,https://www.akc.org/wp-content/uploads/2017/11/Portuguese-Water-Dog-Illo-2.jpg
Retrievers (Chesapeake Bay),4,4,4,3,3,3,3,5,50,https://www.akc.org/wp-content/uploads/2017/11/Chesapeake-Bay-Retriever-Illo-2.jpg
Dalmatians,4,4,4,2,4,3,3,4,51,https://www.akc.org/wp-content/uploads/2017/11/Dalmatian-Illo-2.jpg
St. Bernards,3,4,3,2,3,5,1,3,52,https://www.akc.org/wp-content/uploads/2017/11/Saint-Bernard-Illo-3.jpg
Papillons,4,5,5,2,3,5,5,5,53,https://www.akc.org/wp-content/uploads/2017/11/Papillon-Illo-2.jpg
Australian Cattle Dogs,5,3,4,1,3,3,1,4,54,https://www.akc.org/wp-content/uploads/2017/11/Australian-Cattle-Dog-Illo-2.jpg
Bullmastiffs,4,3,4,1,3,3,1,4,55,https://www.akc.org/wp-content/uploads/2017/11/Bullmastiff-Illo-2.jpg
Samoyeds,4,4,4,3,3,5,5,4,56,https://www.akc.org/wp-content/uploads/2017/11/Samoyed-illo.jpg
Scottish Terriers,3,4,4,3,2,3,4,3,57,https://www.akc.org/wp-content/uploads/2017/11/Scottish-Terrier-Illo-2.jpg
Soft Coated Wheaten Terriers,4,3,3,4,1,5,3,3,58,https://www.akc.org/wp-content/uploads/2017/11/Soft-Coated-Wheaten-Terrier-Illo.jpg
Whippets,4,3,4,1,2,5,1,3,59,https://www.akc.org/wp-content/uploads/2017/11/Whippet-Illo-2.jpg
Pointers (German Wirehaired),5,4,4,2,2,3,3,5,60,https://www.akc.org/wp-content/uploads/2017/11/German-Wirehaired-Pointer-Illo-2.jpg
Chinese Shar-Pei,3,4,3,1,3,3,3,3,61,https://www.akc.org/wp-content/uploads/2017/11/Chinese-Shar-Pei-Illo-2.jpg
Airedale Terriers,3,3,3,3,1,3,3,3,62,https://www.akc.org/wp-content/uploads/2017/11/Airedale-Terrier-illustration.jpg
Wirehaired Pointing Griffons,5,4,5,2,3,5,3,5,63,https://www.akc.org/wp-content/uploads/2017/11/Wirehaired-Pointing-Griffon-Illo-2.jpg
Bull Terriers,4,3,4,2,3,3,3,3,64,https://www.akc.org/wp-content/uploads/2017/11/Bull-Terrrier-Illo.jpg
Alaskan Malamutes,4,3,3,3,3,3,3,5,65,https://s3.amazonaws.com/cdn-origin-etr.akc.org/wp-content/uploads/2017/11/09152345/Alaskan-Malamute-illustration.jpg
Cardigan Welsh Corgis,4,3,4,2,3,4,5,4,66,https://www.akc.org/wp-content/uploads/2019/03/Cardigan-Welsh-Corgi-Illo-2.jpg
Giant Schnauzers,5,4,4,4,3,3,3,5,67,https://www.akc.org/wp-content/uploads/2017/11/Giant-Schnauzer-Illo-2.jpg
Old English Sheepdogs,3,4,4,4,3,5,3,4,68,https://www.akc.org/wp-content/uploads/2017/11/Old-English-Sheepdog-Illo-2.jpg
Italian Greyhounds,3,4,3,1,3,3,3,4,69,https://www.akc.org/wp-content/uploads/2017/11/Italian-Greyhound-Illo-2.jpg
Great Pyrenees,3,3,3,2,3,3,3,3,70,https://www.akc.org/wp-content/uploads/2017/11/Great-Pyrenees-Illo-2.jpg
Dogues de Bordeaux,3,4,4,1,4,3,3,4,71,https://www.akc.org/wp-content/uploads/2017/11/Dogue-de-Bordeaux-Illo-2.jpg
Russell Terriers,5,4,5,2,3,3,4,3,72,https://www.akc.org/wp-content/uploads/2017/11/Russell-Terrier-illustration.jpg
Cairn Terriers,3,3,3,2,2,3,4,3,73,https://www.akc.org/wp-content/uploads/2017/11/Cairn-Terrier-Illo-2.jpg
Irish Wolfhounds,3,3,3,2,3,3,1,3,74,https://www.akc.org/wp-content/uploads/2017/11/Irish-Wolfhound-Illo-2.jpg
Setters (Irish),5,4,4,3,3,5,3,4,75,https://www.akc.org/wp-content/uploads/2017/11/Irish_Setter-Illo.jpg
Greater Swiss Mountain Dogs,4,3,4,2,3,5,3,4,76,https://www.akc.org/wp-content/uploads/2017/11/Greater-Swiss-Mountain-Dog-Illo-2.jpg
Miniature Pinschers,5,4,5,1,3,3,5,3,77,https://www.akc.org/wp-content/uploads/2017/11/Miniature-Pinscher-Illo-2.jpg
Lhasa Apsos,3,5,3,3,1,3,3,3,78,https://www.akc.org/wp-content/uploads/2017/11/Lhasa-Apso-Illo-2.jpg
Chinese Crested,3,4,3,2,1,3,3,4,79,https://www.akc.org/wp-content/uploads/2017/11/Chinese-Crested-Illo-2.jpg
Coton de Tulear,3,4,3,4,2,5,1,4,80,https://www.akc.org/wp-content/uploads/2017/11/Coton-de-Tulear-Illo-2.jpg
Staffordshire Bull Terriers,4,5,4,2,2,5,3,5,81,https://www.akc.org/wp-content/uploads/2017/11/Staffordshire-Bull-Terrier-Illo-2.jpg
American Staffordshire Terriers,3,3,3,1,2,3,3,3,82,https://www.akc.org/wp-content/uploads/2017/11/American-Staffordshire-Terrier-illustration.jpg
Rat Terriers,4,4,5,2,3,5,3,5,83,https://www.akc.org/wp-content/uploads/2017/11/Rat-Terrier-Illo-2.jpg
Chow Chows,3,3,3,3,3,3,1,3,84,https://www.akc.org/wp-content/uploads/2017/11/Chow-Chow-Illo-2.jpg
Anatolian Shepherd Dogs,3,3,3,2,3,3,3,2,85,https://www.akc.org/wp-content/uploads/2017/11/Anatolian-Shepherd-Dog-Illo-2.jpg
Basenjis,4,3,4,1,2,3,1,2,86,https://www.akc.org/wp-content/uploads/2017/11/Basenji-Illo-2.jpg
Spaniels (Boykin),4,4,3,3,3,5,3,4,87,https://www.akc.org/wp-content/uploads/2017/11/Boykin-Spaniel-Illo-2.jpg
Lagotti Romagnoli,4,4,4,2,1,3,2,4,88,https://www.akc.org/wp-content/uploads/2017/11/Lagotto-Romagnolo-illustration.jpg
Brussels Griffons,3,4,3,3,3,3,4,4,89,https://www.akc.org/wp-content/uploads/2017/11/Brussels-Griffon-Illo-2.jpg
Retrievers (Nova Scotia Duck Tolling),5,4,4,2,3,5,2,5,90,https://www.akc.org/wp-content/uploads/2017/11/Nova-Scotia-Duck-Tolling-Retriever-Illo-2.jpg
Norwegian Elkhounds,4,4,4,2,3,3,4,4,91,https://www.akc.org/wp-content/uploads/2017/11/Norwegian-Elkhound-Illo-2.jpg
Standard Schnauzers,3,4,5,3,1,5,3,5,92,https://www.akc.org/wp-content/uploads/2017/11/Standard-Schnauzer-illustration.jpg
Dogo Argentinos,5,4,4,1,4,3,3,5,93,https://www.akc.org/wp-content/uploads/2017/11/Dogo-Argentino-illustration.jpg
Bouviers des Flandres,4,3,3,4,3,3,3,4,94,https://www.akc.org/wp-content/uploads/2017/11/Bouvier-des-Flandres-Illo-2.jpg
Pekingese,3,4,3,3,3,3,1,3,95,https://www.akc.org/wp-content/uploads/2017/11/Pekingese-Illo-2.jpg
Keeshonden,4,5,4,3,3,5,4,5,96,https://www.akc.org/wp-content/uploads/2017/11/Keeshond-Illo-2.jpg
Border Terriers,3,4,3,2,2,5,3,4,97,https://www.akc.org/wp-content/uploads/2017/11/Border-Terrier-Illo-2.jpg
Leonbergers,3,4,4,4,4,5,3,5,98,https://www.akc.org/wp-content/uploads/2017/11/Leonberger-illustration.jpg
Tibetan Terriers,4,4,4,3,3,3,3,3,99,https://www.akc.org/wp-content/uploads/2017/11/Tibetan-Terrier-Illo-2.jpg
Neapolitan Mastiffs,2,3,3,2,3,3,1,3,100,https://www.akc.org/wp-content/uploads/2017/11/Neapolitan-Mastiff-Illo-2.jpg
Setters (English),3,4,4,3,3,4,3,4,101,https://www.akc.org/wp-content/uploads/2017/11/English-Setter-Illo-2.jpg
Retrievers (Flat-Coated),5,5,4,2,3,5,3,5,102,https://www.akc.org/wp-content/uploads/2017/11/Flat-Coated-Retriever-Illo-2.jpg
Borzois,4,3,4,2,3,3,2,2,103,https://www.akc.org/wp-content/uploads/2017/11/Borzoi-Illo-2.jpg
Fox Terriers (Wire),4,4,4,3,2,5,4,4,104,https://www.akc.org/wp-content/uploads/2017/11/Wire-Fox-Terrier-illustration.jpg
Miniature Bull Terriers,4,4,4,1,2,3,5,3,105,https://www.akc.org/wp-content/uploads/2017/11/Miniature-Bull-Terrier-Illo-2.jpg
Belgian Tervuren,4,3,4,2,3,3,3,5,106,https://www.akc.org/wp-content/uploads/2017/11/Belgian-Tervuren-Illo-2.jpg
Setters (Gordon),5,4,4,2,3,3,3,5,107,https://www.akc.org/wp-content/uploads/2017/11/Gordon-Setter-illustration.jpg
Silky Terriers,3,4,3,3,2,3,4,4,108,https://www.akc.org/wp-content/uploads/2017/11/Silky-Terrier-Illo.jpg
Norwich Terriers,4,4,4,2,3,5,4,3,109,https://www.akc.org/wp-content/uploads/2017/11/Norwich-Terrier-illustration.jpg
Spinoni Italiani,3,3,3,2,3,3,2,4,110,https://www.akc.org/wp-content/uploads/2017/11/Spinone-Italiano-Illo.jpg
Japanese Chin,3,4,3,2,3,3,2,3,111,https://www.akc.org/wp-content/uploads/2017/11/Japanese-Chin-Illo-3.jpg
Welsh Terriers,4,4,4,3,2,5,4,4,112,https://www.akc.org/wp-content/uploads/2017/11/Welsh-Terrier-Illo.jpg
Toy Fox Terriers,4,4,4,2,3,3,4,5,113,https://www.akc.org/wp-content/uploads/2017/11/Toy-Fox-Terrier-Illo.jpg
Schipperkes,3,4,3,2,3,3,4,4,114,https://www.akc.org/wp-content/uploads/2017/11/Schipperke-Illo-2.jpg
Parson Russell Terriers,5,4,4,2,2,3,3,4,115,https://www.akc.org/wp-content/uploads/2017/11/Parson-Russell-Terrier-illustration.jpg
Pointers,4,4,4,2,3,3,3,5,116,https://www.akc.org/wp-content/uploads/2017/11/Pointer-Illo-2.jpg
Belgian Sheepdogs,4,3,4,2,3,3,3,5,117,https://www.akc.org/wp-content/uploads/2017/11/Belgian-Sheepdog-Illo-2.jpg
Tibetan Spaniels,3,4,3,2,3,5,3,3,118,https://www.akc.org/wp-content/uploads/2017/11/Tibetan-Spaniel-Illo.jpg
American Eskimo Dogs,4,4,3,3,3,5,3,4,119,https://s3.amazonaws.com/cdn-origin-etr.akc.org/wp-content/uploads/2017/11/12155349/American-Eskimo-Dog-illustration.jpg
Irish Terriers,3,4,4,1,2,5,3,3,120,https://www.akc.org/wp-content/uploads/2017/11/Irish-Terrier-Illo-2.jpg
"""


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(io.StringIO(DATA_CSV))


KO = {
    "Retrievers (Labrador)": "래브라도 리트리버", "Retrievers (Golden)": "골든 리트리버",
    "French Bulldogs": "프렌치 불독", "German Shepherd Dogs": "저먼 셰퍼드", "Bulldogs": "불독",
    "Poodles": "푸들", "Beagles": "비글", "Rottweilers": "로트와일러", "Dachshunds": "닥스훈트",
    "Pembroke Welsh Corgis": "웰시 코기", "Australian Shepherds": "오스트레일리안 셰퍼드",
    "Yorkshire Terriers": "요크셔 테리어", "Boxers": "복서", "Great Danes": "그레이트 데인",
    "Siberian Huskies": "시베리안 허스키", "Cavalier King Charles Spaniels": "캐벌리어 킹 찰스 스패니얼",
    "Doberman Pinschers": "도베르만", "Miniature Schnauzers": "미니어처 슈나우저", "Shih Tzu": "시츄",
    "Boston Terriers": "보스턴 테리어", "Bernese Mountain Dogs": "버니즈 마운틴 도그",
    "Pomeranians": "포메라니안", "Havanese": "하바니즈", "Shetland Sheepdogs": "셔틀랜드 쉽독",
    "Pugs": "퍼그", "Spaniels (Cocker)": "코커 스패니얼", "Border Collies": "보더 콜리",
    "Chihuahuas": "치와와", "Basset Hounds": "바셋 하운드", "Belgian Malinois": "벨지안 말리누아",
    "Maltese": "말티즈", "Collies": "콜리", "Akitas": "아키타", "Samoyeds": "사모예드",
    "Papillons": "파피용", "Dalmatians": "달마시안", "Bichons Frises": "비숑 프리제",
    "Shiba Inu": "시바견", "Pekingese": "페키니즈", "Greyhounds": "그레이하운드",
    "Whippets": "휘핏", "Newfoundlands": "뉴펀들랜드", "Vizslas": "비즐라",
}

# 데이터에 체급(크기) 정보가 없어, 대형견 목록을 별도로 지정해 좁은 집일수록 감점
LARGE = {
    "Retrievers (Labrador)", "Retrievers (Golden)", "German Shepherd Dogs", "Rottweilers", "Great Danes", "Mastiffs",
    "Bernese Mountain Dogs", "Newfoundlands", "St. Bernards", "Doberman Pinschers", "Siberian Huskies", "Akitas",
    "Boxers", "Cane Corso", "Bullmastiffs", "Leonbergers", "Bloodhounds", "Irish Wolfhounds", "Great Pyrenees",
    "Alaskan Malamutes", "Weimaraners", "Vizslas", "Samoyeds", "Belgian Malinois", "Rhodesian Ridgebacks",
    "Pointers (German Shorthaired)", "Australian Shepherds", "Collies", "Standard Schnauzers", "Giant Schnauzers",
    "Bouviers des Flandres", "Borzois", "Anatolian Shepherd Dogs", "Old English Sheepdogs", "Dogues de Bordeaux", "Neapolitan Mastiffs", "Tibetan Mastiffs", "Chow Chows",
    "Retrievers (Chesapeake Bay)", "Setters (Irish)", "Setters (English)", "Setters (Gordon)",
}

# 질문: (키, 질문, {보기: 점수})
QUESTIONS = [
    ("energy", "하루에 반려견 산책·놀이에 쓸 수 있는 시간은?", {"30분 이하": 1, "1시간 정도": 3, "2시간 이상": 5}),
    ("space", "사는 곳의 공간은 어떤가요?", {"원룸·소형 아파트": 1, "일반 아파트": 3, "마당 있는 집": 5}),
    ("alone", "하루 중 집을 비우는 시간은?", {"거의 항상 집에 있어요": 1, "4~6시간": 3, "8시간 이상": 5}),
    ("groom", "털 관리·미용에 쓸 수 있는 노력은?", {"최소한만": 1, "주 1~2회 빗질": 3, "매일도 가능": 5}),
    ("shed", "털 빠짐은 얼마나 감수할 수 있나요?", {"최대한 적었으면": 1, "보통은 괜찮아요": 3, "많이 빠져도 괜찮아요": 5}),
    ("kids", "함께 사는 가족 중 아이가 있나요?", {"없어요": 1, "큰 아이가 있어요": 3, "어린 아이가 있어요": 5}),
    ("noise", "이웃 소음(짖음)에 대한 걱정은?", {"전혀 신경 안 써요": 1, "조금 신경 써요": 3, "매우 민감해요": 5}),
    ("exp", "반려견을 키워본 경험이 있나요?", {"처음이에요": 1, "조금 있어요": 3, "많아요": 5}),
]

TRAIT_LABELS = {
    "Energy Level": "활동량", "Adaptability Level": "적응력(공간)", "Mental Stimulation Needs": "두뇌 자극 필요",
    "Coat Grooming Frequency": "털 관리", "Shedding Level": "털 빠짐", "Good With Young Children": "아이 친화",
    "Barking Level": "짖음", "Trainability Level": "훈련 용이성",
}


def match_scores(a: dict) -> pd.DataFrame:
    """사용자 응답과 견종 특성(1~5)의 불일치를 감점해 0~100점 적합도를 계산."""
    df = load_data().copy()
    clip = lambda x: np.clip(x, 0, None)
    p = np.zeros(len(df))
    p += clip(df["Energy Level"] - a["energy"]) + 0.3 * clip(a["energy"] - df["Energy Level"])  # 활동량: 내가 못 맞춰주면 감점
    p += clip((6 - a["space"]) - df["Adaptability Level"])  # 좁은 집일수록 적응력 높은 견종 필요
    p += df["Breed"].isin(LARGE) * {1: 6, 3: 2.5, 5: 0}[a["space"]]  # 대형견은 좁은 집일수록 크게 감점
    p += 0.7 * clip(df["Mental Stimulation Needs"] - (6 - a["alone"]))  # 오래 비울수록 두뇌 자극 요구 낮은 견종
    p += clip(df["Coat Grooming Frequency"] - a["groom"])
    p += clip(df["Shedding Level"] - a["shed"])
    p += clip(a["kids"] - df["Good With Young Children"])
    p += clip(df["Barking Level"] - (6 - a["noise"]))
    p += 0.6 * clip((6 - a["exp"]) - df["Trainability Level"])  # 초보일수록 훈련이 쉬운 견종
    # 완전 일치 견종끼리 구분되도록 활동량·털 관리·털 빠짐의 '과하게 여유로운' 차이도 약하게 반영
    p += 0.2 * (abs(df["Energy Level"] - a["energy"]) + abs(df["Coat Grooming Frequency"] - a["groom"]) + abs(df["Shedding Level"] - a["shed"]))
    df["적합도"] = clip(100 - p * 5).round(0).astype(int)
    df["견종"] = df["Breed"].map(KO).fillna(df["Breed"])
    # 동점이면 인기 순위가 높은 견종 먼저
    return df.sort_values(["적합도", "Rank2020"], ascending=[False, True]).reset_index(drop=True)


def type_name(a: dict) -> tuple[str, str]:
    if a["energy"] >= 4 and a["space"] >= 3:
        return "🏃 에너자이저 보호자형", "활동적인 생활로 반려견과 함께 뛰어놀 준비가 된 타입!"
    if a["alone"] >= 4:
        return "💼 바쁜 직장인 보호자형", "집을 자주 비우니 혼자서도 잘 지내는 독립적인 친구가 어울려요."
    if a["space"] <= 1:
        return "🏠 아늑한 원룸 보호자형", "작은 공간에서도 오붓하게 지낼 적응력 좋은 친구와 찰떡이에요."
    return "🛋️ 느긋한 집콕 보호자형", "차분하게 곁을 지켜 줄 반려견과 잘 맞는 타입이에요."


# ---------------------------------------------------------------
# 비밀번호
# ---------------------------------------------------------------
if "auth" not in st.session_state:
    st.session_state.auth = False

if not st.session_state.auth:
    st.title("🔒 멍BTI")
    pw = st.text_input("비밀번호를 입력하세요", type="password")
    if st.button("입장"):
        if pw == PASSWORD:
            st.session_state.auth = True
            st.rerun()
        else:
            st.error("비밀번호가 올바르지 않습니다.")
    st.stop()

st.session_state.setdefault("step", 0)
st.session_state.setdefault("answers", {})

st.title("🐶 멍BTI")
st.caption("8개 질문으로 알아보는 나와 맞는 반려견 · 입양 전에 먼저 확인해 보세요")

n = len(QUESTIONS)
step = st.session_state.step

if step == 0:
    st.markdown("### 어떤 반려견이 나와 잘 맞을까요?")
    st.write("생활 패턴을 알려주시면 AKC 기반 공개 데이터에서 인기 상위 견종 중 가장 잘 맞는 친구를 추천해 드려요.")
    if st.button("테스트 시작하기 ▶", type="primary", use_container_width=True):
        st.session_state.step = 1
        st.rerun()

elif 1 <= step <= n:
    key, q, options = QUESTIONS[step - 1]
    st.progress((step - 1) / n, text=f"{step} / {n}")
    st.markdown(f"### Q{step}. {q}")
    for label, score in options.items():
        if st.button(label, key=f"{step}-{label}", use_container_width=True):
            st.session_state.answers[key] = score
            st.session_state.step += 1
            st.rerun()
    if step > 1 and st.button("← 이전 질문"):
        st.session_state.step -= 1
        st.rerun()

else:
    answers = st.session_state.answers
    result = match_scores(answers)
    tname, tdesc = type_name(answers)
    st.progress(1.0, text="완료!")
    st.success(f"당신은 **{tname}**")
    st.write(tdesc)

    st.markdown("## 🏆 추천 TOP 3")
    for i, row in result.head(3).iterrows():
        with st.container(border=True):
            c1, c2 = st.columns([1, 2])
            c1.image(row["Image"], use_container_width=True)
            c2.markdown(f"**{i + 1}위 {row['견종']}**")
            c2.markdown(f"적합도 **{row['적합도']}점**")
            c2.progress(int(row["적합도"]) / 100)
            c2.caption(
                f"활동량 {'★' * int(row['Energy Level'])}{'☆' * (5 - int(row['Energy Level']))} · "
                f"훈련 용이 {'★' * int(row['Trainability Level'])}{'☆' * (5 - int(row['Trainability Level']))} · "
                f"2020 AKC 인기 {int(row['Rank2020'])}위"
            )

    st.markdown("## 📊 추천 TOP 10 적합도")
    st.bar_chart(result.head(10).set_index("견종")["적합도"])

    top = result.iloc[0]
    st.markdown(f"## 🛍️ {top['견종']}와 함께할 준비")
    t1, t2, t3 = st.tabs(["용품·사료", "펫보험·병원", "보호소 입양"])
    with t1:
        st.write(f"{top['견종']} 맞춤 사료와 용품 체크리스트를 제휴 쇼핑몰에서 확인해 보세요.")
        st.link_button("용품 보러가기 (제휴 링크 예시)", "https://www.coupang.com")
    with t2:
        st.write("펫보험 비교와 가까운 동물병원 상담을 연결해 드려요.")
        st.link_button("펫보험 비교하기 (제휴 링크 예시)", "https://www.petlife.co.kr")
    with t3:
        st.write("분양 대신 유기동물 입양도 고려해 보세요. 보호소 연계 서비스를 제공합니다.")
        st.link_button("유기동물 입양 알아보기", "https://www.animal.go.kr")

    with st.expander("💎 프리미엄 리포트 (3,000원)"):
        st.write("첫 달 비용 예상표 · 우리 집 환경별 주의사항 · 예방접종 일정표를 PDF로 받아보세요.")
        st.button("프리미엄 리포트 신청 (데모)")

    st.caption("데이터 출처: Kaggle 'Dog Breeds' (sujaykapadnis, AKC 기반 견종 특성·인기 순위)")
    if st.button("🔄 다시 테스트하기", use_container_width=True):
        st.session_state.step = 0
        st.session_state.answers = {}
        st.rerun()
