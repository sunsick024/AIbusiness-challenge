import streamlit as st
import pandas as pd
import numpy as np
import io
import os
import datetime as dt
from urllib.parse import unquote
import requests
import altair as alt
import plotly.graph_objects as go

st.set_page_config(page_title="멍BTI - 나와 맞는 반려견 찾기", page_icon="🐶", layout="centered")

PASSWORD = "kmis"

# ---------------------------------------------------------------
# 데이터: Kaggle "Dog Breeds" (sujaykapadnis/dog-breeds, AKC 기반)
# breed_traits.csv + breed_rank.csv 를 병합한 뒤 인기 순위 120위 이내 견종(특성 1~5점)만 코드에 포함
# ---------------------------------------------------------------
# 사용 데이터(인기 상위 120종)를 코드 안에 직접 포함 -> 별도 csv 파일 불필요
DATA_CSV = """Breed,Energy Level,Adaptability Level,Mental Stimulation Needs,Coat Grooming Frequency,Shedding Level,Good With Young Children,Barking Level,Trainability Level,Rank2013,Rank2014,Rank2015,Rank2016,Rank2017,Rank2018,Rank2019,Rank2020,Image
Retrievers (Labrador),5,5,4,2,4,5,3,5,1.0,1.0,1.0,1.0,1.0,1.0,1.0,1,https://www.akc.org/wp-content/uploads/2017/11/Labrador-Retriever-illustration.jpg
French Bulldogs,3,5,3,1,3,5,1,4,11.0,9.0,6.0,6.0,4.0,4.0,4.0,2,https://www.akc.org/wp-content/uploads/2017/11/French-Bulldog-Illo-2.jpg
German Shepherd Dogs,5,5,5,2,4,5,3,5,2.0,2.0,2.0,2.0,2.0,2.0,2.0,3,https://www.akc.org/wp-content/uploads/2017/11/German-Shepherd-Dog-Illo-2.jpg
Retrievers (Golden),3,5,4,2,4,5,1,5,3.0,3.0,3.0,3.0,3.0,3.0,3.0,4,https://www.akc.org/wp-content/uploads/2017/11/Golden-Retriever-Illo-2.jpg
Bulldogs,3,3,3,3,3,3,2,4,5.0,4.0,4.0,4.0,5.0,5.0,5.0,5,https://www.akc.org/wp-content/uploads/2017/11/Bulldog-Illo-2.jpg
Poodles,4,4,5,4,1,5,4,5,8.0,7.0,8.0,7.0,7.0,7.0,6.0,6,https://www.akc.org/wp-content/uploads/2017/11/Standard-Poodle-illustration.jpg
Beagles,4,4,4,2,3,5,4,3,4.0,5.0,5.0,5.0,6.0,6.0,7.0,7,https://www.akc.org/wp-content/uploads/2017/11/Beagle-Illo-2.jpg
Rottweilers,3,4,5,1,3,3,1,5,9.0,10.0,9.0,8.0,8.0,8.0,8.0,8,https://www.akc.org/wp-content/uploads/2017/11/Rottweiler-Illo-2.jpg
Pointers (German Shorthaired),5,4,5,2,3,5,3,5,13.0,12.0,11.0,11.0,10.0,9.0,9.0,9,https://www.akc.org/wp-content/uploads/2017/11/German-Shorthaired-Pointer-Illo-2.jpg
Dachshunds,3,4,3,2,2,3,5,4,10.0,11.0,13.0,13.0,13.0,12.0,11.0,10,https://www.akc.org/wp-content/uploads/2017/11/Dachshund-Illo-2.jpg
Pembroke Welsh Corgis,4,4,4,2,4,3,4,4,24.0,22.0,20.0,18.0,15.0,13.0,10.0,11,https://www.akc.org/wp-content/uploads/2017/11/Pembroke-Welsh-Corgi-Illo-2.jpg
Australian Shepherds,5,3,5,2,3,5,3,5,20.0,18.0,17.0,16.0,17.0,15.0,13.0,12,https://www.akc.org/wp-content/uploads/2017/11/Australian-Shepherd-Illo-2.jpg
Yorkshire Terriers,4,5,4,5,1,5,4,4,6.0,6.0,7.0,9.0,9.0,10.0,12.0,13,https://www.akc.org/wp-content/uploads/2017/11/Yorkshire-Terrier-Illo-2.jpg
Boxers,4,3,4,2,2,5,3,4,7.0,8.0,10.0,10.0,11.0,11.0,14.0,14,https://www.akc.org/wp-content/uploads/2017/11/Boxer-Illo-2.jpg
Great Danes,4,4,4,1,3,3,3,3,16.0,15.0,15.0,14.0,14.0,16.0,17.0,15,https://www.akc.org/wp-content/uploads/2017/11/Great-Dane-Illo-2.jpg
Siberian Huskies,5,4,4,2,4,5,5,3,14.0,13.0,12.0,12.0,12.0,14.0,15.0,16,https://www.akc.org/wp-content/uploads/2017/11/Siberian-Husky-Illo.jpg
Cavalier King Charles Spaniels,3,3,3,2,2,5,3,4,18.0,19.0,18.0,19.0,19.0,18.0,16.0,17,https://www.akc.org/wp-content/uploads/2017/11/Cavalier-King-Charles-Spaniel-illo-2.jpg
Doberman Pinschers,5,4,4,1,4,5,3,5,12.0,14.0,14.0,15.0,16.0,17.0,19.0,18,https://www.akc.org/wp-content/uploads/2017/11/Doberman-Pinscher-illustration.jpg
Miniature Schnauzers,3,5,4,4,3,5,5,5,17.0,16.0,16.0,17.0,18.0,19.0,18.0,19,https://www.akc.org/wp-content/uploads/2017/11/Miniature-Schnauzer-Illo-2.jpg
Shih Tzu,3,5,3,4,1,5,3,4,15.0,17.0,19.0,20.0,20.0,20.0,20.0,20,https://www.akc.org/wp-content/uploads/2017/11/Shih-Tzu-Illo-2.jpg
Boston Terriers,4,3,3,2,2,5,2,4,23.0,23.0,22.0,21.0,21.0,21.0,21.0,21,https://www.akc.org/wp-content/uploads/2017/11/Boston-Terrier-Illo-2.jpg
Bernese Mountain Dogs,4,4,3,3,5,5,3,4,32.0,32.0,29.0,27.0,25.0,22.0,23.0,22,https://www.akc.org/wp-content/uploads/2017/11/Bernese-Mountain-Dog-Illo-2.jpg
Pomeranians,3,4,3,3,2,3,4,3,19.0,20.0,21.0,22.0,22.0,23.0,24.0,23,https://www.akc.org/wp-content/uploads/2017/11/Pomeranian-Illo-2.jpg
Havanese,3,5,3,3,2,5,4,4,25.0,25.0,24.0,23.0,23.0,24.0,22.0,24,https://www.akc.org/wp-content/uploads/2017/11/Havanese-Illo-2.jpg
Cane Corso,4,3,3,1,2,3,3,4,50.0,48.0,35.0,40.0,37.0,32.0,30.0,25,https://www.akc.org/wp-content/uploads/2017/11/Cane-Corso-Illo-2.jpg
Spaniels (English Springer),4,4,4,2,3,3,3,5,28.0,28.0,27.0,26.0,27.0,27.0,27.0,26,https://www.akc.org/wp-content/uploads/2017/11/English-Springer-Spaniel-Illo-2.jpg
Shetland Sheepdogs,4,5,4,3,3,5,5,5,21.0,21.0,23.0,24.0,24.0,25.0,25.0,27,https://www.akc.org/wp-content/uploads/2017/11/Shetland-Sheepdog-Illo-2.jpg
Brittanys,5,3,4,3,3,4,3,5,30.0,27.0,26.0,25.0,26.0,26.0,26.0,28,https://www.akc.org/wp-content/uploads/2017/11/Brittany-Illo-2.jpg
Pugs,3,5,3,2,4,5,1,4,31.0,33.0,33.0,32.0,31.0,28.0,31.0,29,https://www.akc.org/wp-content/uploads/2017/11/Pug-Illo-2.jpg
Spaniels (Cocker),4,4,3,4,3,5,3,4,29.0,30.0,30.0,29.0,29.0,30.0,28.0,30,https://www.akc.org/wp-content/uploads/2017/11/Cocker-Spaniel-Illo-2.jpg
Miniature American Shepherds,5,4,5,3,3,5,3,5,,,,,,,,31,https://www.akc.org/wp-content/uploads/2017/11/Miniature-American-Shepherd-illustration.jpg
Border Collies,5,5,5,3,3,3,4,5,44.0,40.0,38.0,38.0,38.0,35.0,33.0,32,https://www.akc.org/wp-content/uploads/2017/11/Border-Collie-Illo-2.jpg
Mastiffs,3,4,3,1,3,5,1,3,26.0,26.0,25.0,28.0,28.0,29.0,32.0,33,https://www.akc.org/wp-content/uploads/2017/11/Mastiff-Illo-2.jpg
Chihuahuas,4,4,3,1,2,1,5,3,22.0,24.0,28.0,30.0,32.0,33.0,35.0,34,https://www.akc.org/wp-content/uploads/2017/11/Chihuahua-Illo-2.jpg
Vizslas,5,5,5,2,3,5,3,5,34.0,34.0,32.0,31.0,30.0,31.0,34.0,35,https://www.akc.org/wp-content/uploads/2017/11/Vizsla-Illo-2.jpg
Basset Hounds,2,3,3,3,2,5,4,3,42.0,42.0,39.0,39.0,39.0,39.0,37.0,36,https://www.akc.org/wp-content/uploads/2017/11/Basset-Hound-Illo-2.jpg
Belgian Malinois,4,3,4,2,3,3,3,5,60.0,60.0,51.0,47.0,44.0,43.0,41.0,37,https://www.akc.org/wp-content/uploads/2017/11/Belgian-Malinois-Illo-2.jpg
Maltese,3,4,3,4,1,3,3,3,27.0,29.0,31.0,33.0,33.0,37.0,36.0,38,https://www.akc.org/wp-content/uploads/2017/11/Maltese-Illo-2.jpg
Weimaraners,5,4,5,2,3,5,3,5,33.0,35.0,34.0,34.0,34.0,36.0,39.0,39,https://www.akc.org/wp-content/uploads/2017/11/Weimaraner-Illo.jpg
Collies,3,4,3,3,3,5,5,4,35.0,36.0,36.0,37.0,40.0,38.0,38.0,40,https://www.akc.org/wp-content/uploads/2017/11/Collie-Illo-2.jpg
Newfoundlands,3,4,3,2,3,5,1,3,37.0,37.0,37.0,35.0,36.0,40.0,40.0,41,https://www.akc.org/wp-content/uploads/2017/11/Newfoundland-Illo-2.jpg
Rhodesian Ridgebacks,3,4,4,2,3,5,2,4,39.0,39.0,40.0,42.0,41.0,41.0,42.0,42,https://www.akc.org/wp-content/uploads/2017/11/Rhodesian-Ridgeback-Illo-2.jpg
Shiba Inu,3,3,4,2,3,3,3,2,46.0,47.0,45.0,44.0,45.0,44.0,45.0,43,https://www.akc.org/wp-content/uploads/2017/11/Shiba-Inu-Illo-2.jpg
West Highland White Terriers,4,4,4,3,3,5,5,3,36.0,38.0,41.0,41.0,42.0,42.0,44.0,44,https://www.akc.org/wp-content/uploads/2017/11/West-Highland-White-Terrier-Illo-2.jpg
Bichons Frises,4,4,3,5,1,5,3,4,40.0,44.0,44.0,45.0,46.0,46.0,43.0,45,https://www.akc.org/wp-content/uploads/2017/11/Bichon-Frise-Illo-2.jpg
Bloodhounds,3,3,3,2,3,3,5,4,48.0,50.0,49.0,52.0,50.0,49.0,51.0,46,https://www.akc.org/wp-content/uploads/2017/11/Bloodhound-Illo-2.jpg
Spaniels (English Cocker),3,4,4,3,3,5,3,4,62.0,62.0,60.0,56.0,52.0,52.0,50.0,47,https://www.akc.org/wp-content/uploads/2017/11/English-Cocker-Spaniel-illustration.jpg
Akitas,4,3,3,3,3,3,2,3,45.0,46.0,46.0,46.0,47.0,47.0,47.0,48,https://s3.amazonaws.com/cdn-origin-etr.akc.org/wp-content/uploads/2017/11/06155318/Akita-illustration.jpg
Portuguese Water Dogs,5,5,5,4,2,5,3,5,49.0,52.0,52.0,51.0,54.0,50.0,49.0,49,https://www.akc.org/wp-content/uploads/2017/11/Portuguese-Water-Dog-Illo-2.jpg
Retrievers (Chesapeake Bay),4,4,4,3,3,3,3,5,43.0,41.0,42.0,43.0,43.0,45.0,46.0,50,https://www.akc.org/wp-content/uploads/2017/11/Chesapeake-Bay-Retriever-Illo-2.jpg
Dalmatians,4,4,4,2,4,3,3,4,64.0,66.0,62.0,62.0,63.0,56.0,60.0,51,https://www.akc.org/wp-content/uploads/2017/11/Dalmatian-Illo-2.jpg
St. Bernards,3,4,3,2,3,5,1,3,47.0,51.0,50.0,49.0,48.0,48.0,48.0,52,https://www.akc.org/wp-content/uploads/2017/11/Saint-Bernard-Illo-3.jpg
Papillons,4,5,5,2,3,5,5,5,38.0,43.0,48.0,53.0,53.0,54.0,53.0,53,https://www.akc.org/wp-content/uploads/2017/11/Papillon-Illo-2.jpg
Australian Cattle Dogs,5,3,4,1,3,3,1,4,58.0,55.0,56.0,54.0,56.0,55.0,55.0,54,https://www.akc.org/wp-content/uploads/2017/11/Australian-Cattle-Dog-Illo-2.jpg
Bullmastiffs,4,3,4,1,3,3,1,4,41.0,45.0,43.0,48.0,51.0,51.0,52.0,55,https://www.akc.org/wp-content/uploads/2017/11/Bullmastiff-Illo-2.jpg
Samoyeds,4,4,4,3,3,5,5,4,67.0,68.0,61.0,65.0,57.0,59.0,59.0,56,https://www.akc.org/wp-content/uploads/2017/11/Samoyed-illo.jpg
Scottish Terriers,3,4,4,3,2,3,4,3,55.0,59.0,58.0,58.0,58.0,57.0,57.0,57,https://www.akc.org/wp-content/uploads/2017/11/Scottish-Terrier-Illo-2.jpg
Soft Coated Wheaten Terriers,4,3,3,4,1,5,3,3,51.0,49.0,47.0,50.0,49.0,53.0,54.0,58,https://www.akc.org/wp-content/uploads/2017/11/Soft-Coated-Wheaten-Terrier-Illo.jpg
Whippets,4,3,4,1,2,5,1,3,59.0,56.0,57.0,60.0,61.0,61.0,58.0,59,https://www.akc.org/wp-content/uploads/2017/11/Whippet-Illo-2.jpg
Pointers (German Wirehaired),5,4,4,2,2,3,3,5,71.0,71.0,68.0,64.0,62.0,63.0,64.0,60,https://www.akc.org/wp-content/uploads/2017/11/German-Wirehaired-Pointer-Illo-2.jpg
Chinese Shar-Pei,3,4,3,1,3,3,3,3,54.0,58.0,59.0,61.0,64.0,64.0,66.0,61,https://www.akc.org/wp-content/uploads/2017/11/Chinese-Shar-Pei-Illo-2.jpg
Airedale Terriers,3,3,3,3,1,3,3,3,56.0,57.0,53.0,55.0,55.0,60.0,61.0,62,https://www.akc.org/wp-content/uploads/2017/11/Airedale-Terrier-illustration.jpg
Wirehaired Pointing Griffons,5,4,5,2,3,5,3,5,80.0,76.0,66.0,66.0,65.0,65.0,63.0,63,https://www.akc.org/wp-content/uploads/2017/11/Wirehaired-Pointing-Griffon-Illo-2.jpg
Bull Terriers,4,3,4,2,3,3,3,3,52.0,53.0,55.0,57.0,60.0,62.0,62.0,64,https://www.akc.org/wp-content/uploads/2017/11/Bull-Terrrier-Illo.jpg
Alaskan Malamutes,4,3,3,3,3,3,3,5,57.0,54.0,54.0,59.0,59.0,58.0,65.0,65,https://s3.amazonaws.com/cdn-origin-etr.akc.org/wp-content/uploads/2017/11/09152345/Alaskan-Malamute-illustration.jpg
Cardigan Welsh Corgis,4,3,4,2,3,4,5,4,75.0,78.0,76.0,69.0,68.0,68.0,67.0,66,https://www.akc.org/wp-content/uploads/2019/03/Cardigan-Welsh-Corgi-Illo-2.jpg
Giant Schnauzers,5,4,4,4,3,3,3,5,83.0,83.0,81.0,79.0,80.0,78.0,72.0,67,https://www.akc.org/wp-content/uploads/2017/11/Giant-Schnauzer-Illo-2.jpg
Old English Sheepdogs,3,4,4,4,3,5,3,4,78.0,77.0,74.0,75.0,70.0,72.0,71.0,68,https://www.akc.org/wp-content/uploads/2017/11/Old-English-Sheepdog-Illo-2.jpg
Italian Greyhounds,3,4,3,1,3,3,3,4,66.0,74.0,71.0,72.0,74.0,73.0,68.0,69,https://www.akc.org/wp-content/uploads/2017/11/Italian-Greyhound-Illo-2.jpg
Great Pyrenees,3,3,3,2,3,3,3,3,69.0,75.0,67.0,67.0,66.0,66.0,70.0,70,https://www.akc.org/wp-content/uploads/2017/11/Great-Pyrenees-Illo-2.jpg
Dogues de Bordeaux,3,4,4,1,4,3,3,4,65.0,63.0,63.0,63.0,67.0,67.0,69.0,71,https://www.akc.org/wp-content/uploads/2017/11/Dogue-de-Bordeaux-Illo-2.jpg
Russell Terriers,5,4,5,2,3,3,4,3,102.0,105.0,104.0,90.0,78.0,82.0,76.0,72,https://www.akc.org/wp-content/uploads/2017/11/Russell-Terrier-illustration.jpg
Cairn Terriers,3,3,3,2,2,3,4,3,61.0,69.0,70.0,70.0,69.0,69.0,73.0,73,https://www.akc.org/wp-content/uploads/2017/11/Cairn-Terrier-Illo-2.jpg
Irish Wolfhounds,3,3,3,2,3,3,1,3,73.0,72.0,69.0,73.0,73.0,76.0,77.0,74,https://www.akc.org/wp-content/uploads/2017/11/Irish-Wolfhound-Illo-2.jpg
Setters (Irish),5,4,4,3,3,5,3,4,72.0,73.0,72.0,76.0,72.0,77.0,80.0,75,https://www.akc.org/wp-content/uploads/2017/11/Irish_Setter-Illo.jpg
Greater Swiss Mountain Dogs,4,3,4,2,3,5,3,4,74.0,80.0,78.0,78.0,75.0,74.0,74.0,76,https://www.akc.org/wp-content/uploads/2017/11/Greater-Swiss-Mountain-Dog-Illo-2.jpg
Miniature Pinschers,5,4,5,1,3,3,5,3,53.0,61.0,64.0,68.0,71.0,70.0,75.0,77,https://www.akc.org/wp-content/uploads/2017/11/Miniature-Pinscher-Illo-2.jpg
Lhasa Apsos,3,5,3,3,1,3,3,3,63.0,67.0,65.0,71.0,77.0,71.0,79.0,78,https://www.akc.org/wp-content/uploads/2017/11/Lhasa-Apso-Illo-2.jpg
Chinese Crested,3,4,3,2,1,3,3,4,68.0,65.0,75.0,77.0,79.0,79.0,81.0,79,https://www.akc.org/wp-content/uploads/2017/11/Chinese-Crested-Illo-2.jpg
Coton de Tulear,3,4,3,4,2,5,1,4,,,,,,,,80,https://www.akc.org/wp-content/uploads/2017/11/Coton-de-Tulear-Illo-2.jpg
Staffordshire Bull Terriers,4,5,4,2,2,5,3,5,79.0,79.0,79.0,82.0,82.0,80.0,83.0,81,https://www.akc.org/wp-content/uploads/2017/11/Staffordshire-Bull-Terrier-Illo-2.jpg
American Staffordshire Terriers,3,3,3,1,2,3,3,3,76.0,84.0,77.0,81.0,83.0,85.0,86.0,82,https://www.akc.org/wp-content/uploads/2017/11/American-Staffordshire-Terrier-illustration.jpg
Rat Terriers,4,4,5,2,3,5,3,5,,,,,,,,83,https://www.akc.org/wp-content/uploads/2017/11/Rat-Terrier-Illo-2.jpg
Chow Chows,3,3,3,3,3,3,1,3,70.0,70.0,73.0,74.0,76.0,75.0,78.0,84,https://www.akc.org/wp-content/uploads/2017/11/Chow-Chow-Illo-2.jpg
Anatolian Shepherd Dogs,3,3,3,2,3,3,3,2,93.0,94.0,92.0,84.0,86.0,90.0,96.0,85,https://www.akc.org/wp-content/uploads/2017/11/Anatolian-Shepherd-Dog-Illo-2.jpg
Basenjis,4,3,4,1,2,3,1,2,85.0,86.0,87.0,88.0,84.0,87.0,88.0,86,https://www.akc.org/wp-content/uploads/2017/11/Basenji-Illo-2.jpg
Spaniels (Boykin),4,4,3,3,3,5,3,4,121.0,108.0,107.0,110.0,98.0,100.0,90.0,87,https://www.akc.org/wp-content/uploads/2017/11/Boykin-Spaniel-Illo-2.jpg
Lagotti Romagnoli,4,4,4,2,1,3,2,4,,,,,,,,88,https://www.akc.org/wp-content/uploads/2017/11/Lagotto-Romagnolo-illustration.jpg
Brussels Griffons,3,4,3,3,3,3,4,4,84.0,91.0,95.0,97.0,94.0,98.0,98.0,89,https://www.akc.org/wp-content/uploads/2017/11/Brussels-Griffon-Illo-2.jpg
Retrievers (Nova Scotia Duck Tolling),5,4,4,2,3,5,2,5,97.0,99.0,99.0,87.0,89.0,83.0,87.0,90,https://www.akc.org/wp-content/uploads/2017/11/Nova-Scotia-Duck-Tolling-Retriever-Illo-2.jpg
Norwegian Elkhounds,4,4,4,2,3,3,4,4,103.0,103.0,88.0,94.0,91.0,97.0,94.0,91,https://www.akc.org/wp-content/uploads/2017/11/Norwegian-Elkhound-Illo-2.jpg
Standard Schnauzers,3,4,5,3,1,5,3,5,90.0,90.0,91.0,85.0,90.0,89.0,99.0,92,https://www.akc.org/wp-content/uploads/2017/11/Standard-Schnauzer-illustration.jpg
Dogo Argentinos,5,4,4,1,4,3,3,5,,,,,,,,93,https://www.akc.org/wp-content/uploads/2017/11/Dogo-Argentino-illustration.jpg
Bouviers des Flandres,4,3,3,4,3,3,3,4,82.0,81.0,83.0,83.0,85.0,84.0,93.0,94,https://www.akc.org/wp-content/uploads/2017/11/Bouvier-des-Flandres-Illo-2.jpg
Pekingese,3,4,3,3,3,3,1,3,77.0,82.0,80.0,93.0,88.0,92.0,84.0,95,https://www.akc.org/wp-content/uploads/2017/11/Pekingese-Illo-2.jpg
Keeshonden,4,5,4,3,3,5,4,5,86.0,87.0,84.0,92.0,87.0,95.0,89.0,96,https://www.akc.org/wp-content/uploads/2017/11/Keeshond-Illo-2.jpg
Border Terriers,3,4,3,2,2,5,3,4,81.0,85.0,82.0,86.0,92.0,88.0,85.0,97,https://www.akc.org/wp-content/uploads/2017/11/Border-Terrier-Illo-2.jpg
Leonbergers,3,4,4,4,4,5,3,5,98.0,104.0,93.0,95.0,100.0,93.0,97.0,98,https://www.akc.org/wp-content/uploads/2017/11/Leonberger-illustration.jpg
Tibetan Terriers,4,4,4,3,3,3,3,3,88.0,88.0,90.0,91.0,101.0,96.0,103.0,99,https://www.akc.org/wp-content/uploads/2017/11/Tibetan-Terrier-Illo-2.jpg
Neapolitan Mastiffs,2,3,3,2,3,3,1,3,111.0,114.0,106.0,99.0,107.0,102.0,102.0,100,https://www.akc.org/wp-content/uploads/2017/11/Neapolitan-Mastiff-Illo-2.jpg
Setters (English),3,4,4,3,3,4,3,4,91.0,89.0,96.0,102.0,95.0,94.0,100.0,101,https://www.akc.org/wp-content/uploads/2017/11/English-Setter-Illo-2.jpg
Retrievers (Flat-Coated),5,5,4,2,3,5,3,5,94.0,92.0,86.0,89.0,96.0,91.0,106.0,102,https://www.akc.org/wp-content/uploads/2017/11/Flat-Coated-Retriever-Illo-2.jpg
Borzois,4,3,4,2,3,3,2,2,99.0,102.0,89.0,98.0,102.0,103.0,107.0,103,https://www.akc.org/wp-content/uploads/2017/11/Borzoi-Illo-2.jpg
Fox Terriers (Wire),4,4,4,3,2,5,4,4,96.0,95.0,94.0,101.0,99.0,101.0,101.0,104,https://www.akc.org/wp-content/uploads/2017/11/Wire-Fox-Terrier-illustration.jpg
Miniature Bull Terriers,4,4,4,1,2,3,5,3,125.0,129.0,121.0,120.0,115.0,110.0,114.0,105,https://www.akc.org/wp-content/uploads/2017/11/Miniature-Bull-Terrier-Illo-2.jpg
Belgian Tervuren,4,3,4,2,3,3,3,5,108.0,110.0,98.0,107.0,103.0,106.0,105.0,106,https://www.akc.org/wp-content/uploads/2017/11/Belgian-Tervuren-Illo-2.jpg
Setters (Gordon),5,4,4,2,3,3,3,5,105.0,100.0,105.0,104.0,104.0,115.0,115.0,107,https://www.akc.org/wp-content/uploads/2017/11/Gordon-Setter-illustration.jpg
Silky Terriers,3,4,3,3,2,3,4,4,92.0,101.0,102.0,100.0,106.0,112.0,111.0,108,https://www.akc.org/wp-content/uploads/2017/11/Silky-Terrier-Illo.jpg
Norwich Terriers,4,4,4,2,3,5,4,3,89.0,97.0,103.0,103.0,105.0,108.0,104.0,109,https://www.akc.org/wp-content/uploads/2017/11/Norwich-Terrier-illustration.jpg
Spinoni Italiani,3,3,3,2,3,3,2,4,117.0,118.0,112.0,105.0,111.0,109.0,118.0,110,https://www.akc.org/wp-content/uploads/2017/11/Spinone-Italiano-Illo.jpg
Japanese Chin,3,4,3,2,3,3,2,3,87.0,93.0,97.0,108.0,108.0,104.0,110.0,111,https://www.akc.org/wp-content/uploads/2017/11/Japanese-Chin-Illo-3.jpg
Welsh Terriers,4,4,4,3,2,5,4,4,104.0,106.0,108.0,111.0,109.0,107.0,112.0,112,https://www.akc.org/wp-content/uploads/2017/11/Welsh-Terrier-Illo.jpg
Toy Fox Terriers,4,4,4,2,3,3,4,5,107.0,115.0,110.0,116.0,112.0,111.0,109.0,113,https://www.akc.org/wp-content/uploads/2017/11/Toy-Fox-Terrier-Illo.jpg
Schipperkes,3,4,3,2,3,3,4,4,109.0,109.0,109.0,112.0,110.0,105.0,108.0,114,https://www.akc.org/wp-content/uploads/2017/11/Schipperke-Illo-2.jpg
Parson Russell Terriers,5,4,4,2,2,3,3,4,100.0,116.0,111.0,109.0,119.0,117.0,120.0,115,https://www.akc.org/wp-content/uploads/2017/11/Parson-Russell-Terrier-illustration.jpg
Pointers,4,4,4,2,3,3,3,5,114.0,119.0,114.0,117.0,113.0,114.0,117.0,116,https://www.akc.org/wp-content/uploads/2017/11/Pointer-Illo-2.jpg
Belgian Sheepdogs,4,3,4,2,3,3,3,5,119.0,123.0,120.0,129.0,120.0,125.0,128.0,117,https://www.akc.org/wp-content/uploads/2017/11/Belgian-Sheepdog-Illo-2.jpg
Tibetan Spaniels,3,4,3,2,3,5,3,3,106.0,122.0,115.0,118.0,121.0,119.0,119.0,118,https://www.akc.org/wp-content/uploads/2017/11/Tibetan-Spaniel-Illo.jpg
American Eskimo Dogs,4,4,3,3,3,5,3,4,110.0,120.0,118.0,122.0,118.0,122.0,122.0,119,https://s3.amazonaws.com/cdn-origin-etr.akc.org/wp-content/uploads/2017/11/12155349/American-Eskimo-Dog-illustration.jpg
Irish Terriers,3,4,4,1,2,5,3,3,123.0,125.0,113.0,115.0,114.0,116.0,121.0,120,https://www.akc.org/wp-content/uploads/2017/11/Irish-Terrier-Illo-2.jpg
"""


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(DATA_CSV))
    df["견종"] = df["Breed"].map(KO).fillna(df["Breed"])
    return df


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
st.caption("나와 맞는 반려견 찾기 · 인기 추이 · 견종 비교 · 양육비 · 유기견 입양까지 한 곳에서")

YEARS = list(range(2013, 2021))
API_URL = "https://apis.data.go.kr/1543061/abandonmentPublicService_v2/abandonmentPublic_v2"


def quiz_tab():
    n = len(QUESTIONS)
    step = st.session_state.step
    if step == 0:
        st.markdown("### 어떤 반려견이 나와 잘 맞을까요?")
        st.write("생활 패턴을 알려주시면 AKC 기반 공개 데이터에서 인기 상위 견종 중 가장 잘 맞는 친구를 추천해 드려요.")
        if st.button("테스트 시작하기 ▶", type="primary", width="stretch"):
            st.session_state.step = 1
            st.rerun()
    elif 1 <= step <= n:
        key, q, options = QUESTIONS[step - 1]
        st.progress((step - 1) / n, text=f"{step} / {n}")
        st.markdown(f"### Q{step}. {q}")
        for label, score in options.items():
            if st.button(label, key=f"{step}-{label}", width="stretch"):
                st.session_state.answers[key] = score
                st.session_state.step += 1
                st.rerun()
        if step > 1 and st.button("← 이전 질문"):
            st.session_state.step -= 1
            st.rerun()
    else:
        answers = st.session_state.answers
        result = match_scores(answers)
        st.session_state.top_names = list(result.head(3)["견종"])  # 유기견 탭에서 활용
        tname, tdesc = type_name(answers)
        st.progress(1.0, text="완료!")
        st.success(f"당신은 **{tname}**")
        st.write(tdesc)
        st.markdown("## 🏆 추천 TOP 3")
        for i, row in result.head(3).iterrows():
            with st.container(border=True):
                c1, c2 = st.columns([1, 2])
                c1.image(row["Image"], width="stretch")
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
        st.markdown(f"## 🛍️ {result.iloc[0]['견종']}와 함께할 준비")
        l1, l2, l3 = st.columns(3)
        l1.link_button("용품·사료 (제휴 예시)", "https://www.coupang.com", width="stretch")
        l2.link_button("펫보험 비교 (제휴 예시)", "https://www.petlife.co.kr", width="stretch")
        l3.link_button("보호소 입양 안내", "https://www.animal.go.kr", width="stretch")
        st.info("다른 탭에서 인기 추이, 견종 비교, 양육비 계산, 유기견 입양 정보를 이어서 확인해 보세요!")
        with st.expander("💎 프리미엄 리포트 (3,000원)"):
            st.write("첫 달 비용 예상표 · 우리 집 환경별 주의사항 · 예방접종 일정표를 PDF로 받아보세요.")
            st.button("프리미엄 리포트 신청 (데모)")
        if st.button("🔄 다시 테스트하기", width="stretch"):
            st.session_state.step = 0
            st.session_state.answers = {}
            st.rerun()


def trend_tab():
    df = load_data()
    st.markdown("### 📈 견종 인기 순위 추이 (AKC 2013~2020)")
    names = list(df["견종"])
    default = st.session_state.get("top_names", names[:3])
    default = [d for d in default if d in names] or names[:3]
    picked = st.multiselect("견종 선택 (최대 6개)", names, default=default[:3], max_selections=6)
    if not picked:
        st.info("견종을 하나 이상 선택해 주세요.")
        return
    sub = df[df["견종"].isin(picked)]
    long = sub.melt(id_vars="견종", value_vars=[f"Rank{y}" for y in YEARS], var_name="연도", value_name="순위")
    long["연도"] = long["연도"].str.replace("Rank", "")
    long = long.dropna()
    chart = (
        alt.Chart(long).mark_line(point=True)
        .encode(x=alt.X("연도:O"), y=alt.Y("순위:Q", scale=alt.Scale(reverse=True), title="순위 (1위가 위)"), color="견종:N")
        .properties(height=380)
    )
    st.altair_chart(chart, width="stretch")
    best = sub.sort_values("Rank2020").iloc[0]
    st.caption(f"2020년 기준 선택 견종 중 가장 인기 있는 견종은 {best['견종']}({int(best['Rank2020'])}위)예요. 순위가 오를수록 선호가 늘어난 견종이에요.")


def compare_tab():
    df = load_data()
    st.markdown("### ⚖️ 견종 비교")
    names = list(df["견종"])
    c1, c2 = st.columns(2)
    a = c1.selectbox("견종 A", names, index=0)
    b = c2.selectbox("견종 B", names, index=min(2, len(names) - 1))
    labels = list(TRAIT_LABELS.values())
    fig = go.Figure()
    for nm, color in ((a, "#E8833A"), (b, "#2F8F83")):
        row = df[df["견종"] == nm].iloc[0]
        vals = [int(row[k]) for k in TRAIT_LABELS]
        fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=labels + labels[:1], fill="toself", name=nm, line_color=color))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0, 5], visible=True)), height=450, margin=dict(t=30, b=30))
    st.plotly_chart(fig, width="stretch")
    ca, cb = st.columns(2)
    for col, nm in ((ca, a), (cb, b)):
        row = df[df["견종"] == nm].iloc[0]
        col.image(row["Image"], width=180)
        col.caption(f"{nm} · 2020 AKC 인기 {int(row['Rank2020'])}위" + (" · 대형견" if row["Breed"] in LARGE else ""))


# 양육비 가정치 (만원/월): 사료, 간식·용품, 병원(접종·구충 월 환산), 보험, 미용
COST = {
    "소형견": dict(food=3, supply=2, medical=3, insurance=3, groom=4, first=40),
    "중형견": dict(food=6, supply=3, medical=4, insurance=4.5, groom=6, first=55),
    "대형견": dict(food=10, supply=5, medical=6, insurance=6, groom=10, first=70),
}


def cost_tab():
    df = load_data()
    st.markdown("### 💰 양육비 계산기")
    st.caption("단가는 서비스 설계용 가정치이며 실제 비용은 지역·제품·병원에 따라 달라집니다.")
    breed = st.selectbox("관심 견종 (크기 기본값에 사용)", list(df["견종"]))
    is_large = df[df["견종"] == breed].iloc[0]["Breed"] in LARGE
    size = st.radio("크기", list(COST), index=2 if is_large else 0, horizontal=True, key=f"size_{breed}")
    c1, c2, c3 = st.columns(3)
    premium = c1.checkbox("프리미엄 사료", value=False)
    insured = c2.checkbox("펫보험 가입", value=True)
    groomed = c3.checkbox("정기 미용(월 1회)", value=False)
    c = COST[size]
    items = {
        "사료": c["food"] * (1.5 if premium else 1),
        "간식·용품": c["supply"],
        "병원(접종·구충)": c["medical"],
        "보험": c["insurance"] if insured else 0,
        "미용": c["groom"] if groomed else 0,
    }
    monthly = sum(items.values())
    m1, m2, m3 = st.columns(3)
    m1.metric("월 예상 비용", f"{monthly:.1f}만원")
    m2.metric("연 예상 비용", f"{monthly * 12:.0f}만원")
    m3.metric("입양 초기 비용", f"{c['first']}만원")
    st.bar_chart(pd.Series(items, name="만원/월"))
    st.caption(f"입양 첫 해 총액 약 {monthly * 12 + c['first']:.0f}만원 (초기 비용 + 12개월). 입양 초기 비용은 등록·예방접종·기본 용품 기준 가정치입니다.")


def get_key() -> str:
    try:
        return st.secrets["DATA_GO_KR_KEY"]
    except Exception:
        return os.environ.get("DATA_GO_KR_KEY", "")


@st.cache_data(ttl=600, show_spinner="유기동물 정보를 불러오는 중...")
def fetch_strays(key: str, bgnde: str, endde: str, state: str) -> list:
    params = {"serviceKey": unquote(key), "bgnde": bgnde, "endde": endde, "upkind": "417000",
              "pageNo": 1, "numOfRows": 300, "_type": "json"}
    if state:
        params["state"] = state
    r = requests.get(API_URL, params=params, timeout=20)
    try:
        js = r.json()
    except ValueError:
        raise RuntimeError(f"응답을 해석하지 못했어요. 인증키를 확인해 주세요. ({r.text[:150]})")
    if isinstance(js, dict) and "OpenAPI_ServiceResponse" in js:  # 게이트웨이 오류 형식
        h = js["OpenAPI_ServiceResponse"].get("cmmMsgHeader", {})
        hint = " (구조동물 조회 서비스 활용신청과 승인 여부를 확인하세요)" if h.get("returnReasonCode") == "30" else ""
        raise RuntimeError(f"API 오류 [{h.get('returnReasonCode', '')}] {h.get('returnAuthMsg') or h.get('errMsg', '')}{hint}")
    resp = js.get("response", js) if isinstance(js, dict) else {}
    header = resp.get("header") if isinstance(resp.get("header"), dict) else resp
    code = str(header.get("resultCode", header.get("returnReasonCode", header.get("errorCode", ""))))
    msg = header.get("resultMsg", header.get("returnAuthMsg", header.get("errorMsg", "")))
    body = resp.get("body")
    if code not in ("00", "0") or not isinstance(body, dict):
        if code in ("00", "0") and body is None:
            return []
        raise RuntimeError(f"API 오류 [{code or '코드 없음'}] {msg or ''} / 응답 원문: {str(js)[:250]}")
    items = body.get("items") or {}
    item = items.get("item", []) if isinstance(items, dict) else []
    return [item] if isinstance(item, dict) else item


def pick(d: dict, *names, default="-"):
    for n in names:
        if d.get(n) not in (None, ""):
            return d[n]
    return default


def adopt_tab():
    st.markdown("### 🏠 유기견 입양 정보")
    st.caption("국가동물보호정보시스템(공공데이터포털) 구조동물 조회 API 실시간 데이터")
    key = get_key()
    if not key:
        st.warning("API 인증키가 설정되지 않았어요. 앱 설정(Secrets)에 DATA_GO_KR_KEY를 등록하면 실시간 유기견 정보가 표시됩니다.")
        st.link_button("보호소 입양 안내 (동물보호관리시스템)", "https://www.animal.go.kr")
        return
    c1, c2, c3 = st.columns(3)
    days = c1.selectbox("조회 기간", [7, 14, 30], index=1, format_func=lambda d: f"최근 {d}일")
    state_label = c2.selectbox("상태", ["공고중", "보호중", "전체"])
    region = c3.selectbox("지역", ["전체", "서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주"], index=0)
    today = dt.date.today()
    state = {"공고중": "notice", "보호중": "protect", "전체": ""}[state_label]
    try:
        items = fetch_strays(key, (today - dt.timedelta(days=days)).strftime("%Y%m%d"), today.strftime("%Y%m%d"), state)
    except Exception as e:
        st.error(f"유기견 정보를 불러오지 못했어요: {e}")
        return
    if region != "전체":
        items = [i for i in items if region in (str(pick(i, "orgNm", default="")) + str(pick(i, "careAddr", default="")))]
    tops = [t.replace(" ", "") for t in st.session_state.get("top_names", [])]
    if tops and st.checkbox(f"내 추천 견종({', '.join(st.session_state.top_names)})만 보기"):
        items = [i for i in items if any(t in str(pick(i, "kindFullNm", "kindNm", default="")).replace(" ", "") for t in tops)]
    st.write(f"조회 결과 **{len(items)}마리**")
    if not items:
        st.info("조건에 맞는 유기견이 없어요. 기간이나 지역을 넓혀 보세요.")
        return
    show = st.slider("표시할 개수", 3, min(30, max(3, len(items))), min(9, len(items)))
    cols = st.columns(3)
    for idx, it in enumerate(items[:show]):
        with cols[idx % 3].container(border=True):
            img = pick(it, "popfile1", "popfile", "filename", default="")
            if img:
                st.image(img, width="stretch")
            st.markdown(f"**{pick(it, 'kindFullNm', 'kindNm')}**")
            st.caption(f"{pick(it, 'sexCd')} · {pick(it, 'age')} · {pick(it, 'weight')}")
            st.caption(f"발견: {pick(it, 'happenPlace')}")
            st.caption(f"보호소: {pick(it, 'careNm')} ({pick(it, 'careTel')})")
            st.caption(f"공고번호: {pick(it, 'noticeNo')}")
    st.caption("입양 문의는 해당 보호소 또는 동물보호관리시스템(animal.go.kr)을 통해 진행해 주세요.")


tab_names = ["🐶 성향 테스트", "📈 인기 추이", "⚖️ 견종 비교", "💰 양육비", "🏠 유기견 입양"]
tabs = st.tabs(tab_names)
with tabs[0]:
    quiz_tab()
with tabs[1]:
    trend_tab()
with tabs[2]:
    compare_tab()
with tabs[3]:
    cost_tab()
with tabs[4]:
    adopt_tab()
st.caption("데이터 출처: Kaggle 'Dog Breeds'(AKC), 공공데이터포털 국가동물보호정보시스템 구조동물 조회 서비스")
