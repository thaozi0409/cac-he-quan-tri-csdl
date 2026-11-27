# Sinh vector anh bang CLIP ViT-B/32 (512 chieu) va ghi vao cot vec_hinh_anh cua DICH_VU.
# Cach dung:  python nap_vector_anh_clip.py <ma_dv> <duong_dan_anh>
# Mat khau doc tu bien moi truong PETSPA_PASSWORD, khong ghi thang trong ma nguon.
import array
import os
import sys

import oracledb
from PIL import Image
from sentence_transformers import SentenceTransformer


def main():
    ma_dv, duong_dan = int(sys.argv[1]), sys.argv[2]

    print("Dang tai mo hinh CLIP...")
    model = SentenceTransformer("clip-ViT-B-32")

    print("Dang ma hoa anh:", duong_dan)
    vec = model.encode(Image.open(duong_dan).convert("RGB"))     # 512 so thuc

    conn = oracledb.connect(user="petspa",
                            password=os.environ["PETSPA_PASSWORD"],
                            dsn="localhost:1521/FREEPDB1")
    cur = conn.cursor()
    cur.execute("UPDATE dich_vu SET vec_hinh_anh = :v WHERE ma_dv = :id",
                {"v": array.array("f", vec), "id": ma_dv})
    conn.commit()
    print("Da luu vec_hinh_anh cho dich vu", ma_dv, "-", cur.rowcount, "dong")

    # Kiem tra: goi package tim dich vu co anh giong anh vua nap
    rc = cur.callfunc("ai_search_pkg.search_by_image", oracledb.DB_TYPE_CURSOR,
                      [array.array("f", vec), 3])
    for row in rc:
        print(row)
    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
